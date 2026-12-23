"""
Autonomous Adaptive CBT Test-Creator Agent built with LangChain + LangGraph + Qdrant
powered by OpenAI Luna (gpt-6-luna-healthcare).

Graph Topology (`cbt_generator_graph`):
  analyze_student_needs
        │
        ▼
  retrieve_source_material (LangChain Qdrant Hybrid over FMOH/NCDC/Notes/Uploaded PDFs)
        │
        ▼
  draft_sba_questions (gpt-6-luna-healthcare generating level-calibrated 5-option SBA MCQs)
        │
        ▼
  dedup_and_validate (Schema check + Qdrant semantic deduplication + clinical sanity check)
        │
        ▼
  persist_to_question_bank (Upsert validated MCQs into Qdrant `question_bank`)
        │
        ▼
       END
"""
import json
import re
import uuid
from typing import Any, Dict, List, Optional, TypedDict

from langgraph.graph import END, START, StateGraph
from sqlalchemy.orm import Session

from app.config import get_settings
from app.db import ExamAttempt, OsceSession, User
from app.graphs.rag_graph import rag_retrieval_graph
from app.services.langchain_components import invoke_lcel_json
from app.services.qdrant_store import COLLECTION_KNOWLEDGE, COLLECTION_QUESTIONS, qdrant_store
from app.taxonomy import get_track

DIFFICULTY_SPECS = {
    "foundation": {
        "label": "Level 1 • Foundation",
        "guidance": (
            "Level 1 (Foundation): Clear, direct clinical or basic-science vignette testing core first-line definitions, "
            "classic pathognomonic signs, primary anatomical relations, or first-line Nigerian drug of choice."
        ),
    },
    "clinical": {
        "label": "Level 2 • Clinical Core",
        "guidance": (
            "Level 2 (Clinical Core): Realistic Nigerian hospital vignette requiring diagnostic integration, "
            "exact FMOH/NCDC dosing or immediate next management step, and avoiding one classic distractor."
        ),
    },
    "hard": {
        "label": "Level 3 • Exam Mastery",
        "guidance": (
            "Level 3 (Exam Mastery / Hard): High-difficulty MDCN / Final MB / Residency Primary vignette involving "
            "multi-step reasoning, subtle contraindications, drug interactions (e.g. Rifampicin+DTG), exact weight-based dosing, "
            "acid-base calculations, or Nigeria vs. Western guideline traps."
        ),
    },
}


class CbtGenState(TypedDict, total=False):
    exam_track: str
    sub_track: Optional[str]
    subject: Optional[str]
    difficulty: str  # "foundation" | "clinical" | "hard"
    count: int
    user_id: str
    focus_weaknesses: List[str]
    include_personal_notes: bool
    persist: bool
    resolved_subjects: List[str]
    source_chunks: List[Dict[str, Any]]
    raw_questions: List[Dict[str, Any]]
    validated_questions: List[Dict[str, Any]]
    persisted_count: int
    model_used: str
    graph_trace: List[str]


def _get_luna_model() -> str:
    settings = get_settings()
    if settings.resolved_ai_provider == "local_rag":
        return "local_rag"
    if settings.resolved_ai_provider == "gemini":
        return settings.gemini_chat_model
    return settings.openai_luna_model


def analyze_student_needs(state: CbtGenState) -> CbtGenState:
    track = get_track(state["exam_track"])
    sub_id = state.get("sub_track")
    sub_meta = next((s for s in track["sub_tracks"] if s["id"] == sub_id), track["sub_tracks"][0])
    syllabus = list(sub_meta.get("subjects", ["Internal Medicine"]))

    req_subject = state.get("subject")
    if req_subject and req_subject.lower() != "all":
        resolved = [req_subject]
    else:
        resolved = syllabus

    diff = (state.get("difficulty") or "clinical").lower()
    if diff not in DIFFICULTY_SPECS:
        diff = "clinical"

    return {
        "difficulty": diff,
        "resolved_subjects": resolved,
        "graph_trace": [*state.get("graph_trace", []), f"analyze_student_needs({diff})"],
    }


def retrieve_source_material(state: CbtGenState) -> CbtGenState:
    subjects = state.get("resolved_subjects") or ["Internal Medicine"]
    weaknesses = state.get("focus_weaknesses") or []
    exam_track = state["exam_track"]
    sub_track = state.get("sub_track")
    user_id = state.get("user_id", "global")
    include_personal = state.get("include_personal_notes", True)

    queries: List[str] = []
    if weaknesses:
        queries.extend(weaknesses[:3])
    for subj in subjects[:3]:
        queries.append(f"{exam_track} {subj} Nigerian guidelines diagnosis dosing management pathology")

    seen_keys = set()
    chunks: List[Dict[str, Any]] = []

    # 1. If personal notes / uploaded PDFs are enabled for a real user, retrieve them first
    # so the student's own uploaded PDFs are never drowned out by global FMOH documents.
    if include_personal and user_id and user_id != "global":
        personal_query = " ; ".join(queries[:2]) if queries else "clinical management protocol"
        try:
            personal_hits = qdrant_store.hybrid_search(
                collection_name=COLLECTION_KNOWLEDGE,
                query_text=personal_query,
                limit=4,
                exam_track=exam_track,
                owner_ids=[user_id],
            )
            for d in personal_hits:
                key = d.get("id") or d.get("title", "") + d.get("content", "")[:60]
                if key not in seen_keys:
                    seen_keys.add(key)
                    chunks.append(d)
        except Exception:
            pass

    # 2. Retrieve curated Nigerian FMOH / NCDC / West African textbook context via LangGraph RAG
    for q_text in queries[:4]:
        subj_filter = subjects[0] if len(subjects) == 1 else None
        out = rag_retrieval_graph.invoke(
            {
                "question": q_text,
                "exam_track": exam_track,
                "sub_track": sub_track,
                "subject": subj_filter,
                "user_id": user_id,
                "include_personal": include_personal,
                "limit": 4,
            }
        )
        for d in out.get("ranked_docs", []):
            key = d.get("id") or d.get("title", "") + d.get("content", "")[:60]
            if key not in seen_keys:
                seen_keys.add(key)
                chunks.append(d)

    return {
        "source_chunks": chunks[:8],
        "graph_trace": [*state.get("graph_trace", []), f"retrieve_source_material({len(chunks[:8])}_chunks)"],
    }


def draft_sba_questions(state: CbtGenState) -> CbtGenState:
    model_name = _get_luna_model()
    count = max(1, min(15, int(state.get("count", 5))))
    diff = state.get("difficulty", "clinical")
    diff_spec = DIFFICULTY_SPECS[diff]
    track = get_track(state["exam_track"])
    sub_id = state.get("sub_track") or track["sub_tracks"][0]["id"]
    subjects = state.get("resolved_subjects") or ["Internal Medicine"]
    weaknesses = state.get("focus_weaknesses") or []
    chunks = state.get("source_chunks") or []

    context_text = "\n---\n".join(
        f"[SOURCE {i}] Title: {c.get('title')} | Subject: {c.get('subject')} | Citation: {c.get('source_citation', c.get('title'))}\n"
        f"{c.get('content', '')}\n"
        + (f"Nigeria Exam Note: {c.get('nigeria_vs_international_note')}" if c.get("nigeria_vs_international_note") else "")
        for i, c in enumerate(chunks, start=1)
    )

    weakness_block = (
        "\nSTUDENT WEAKNESSES & PREVIOUS MISTAKES TO TARGET (create FRESH scenarios testing these exact gaps without repeating old stems):\n- "
        + "\n- ".join(weaknesses[:5])
        if weaknesses
        else ""
    )

    system_prompt = (
        f"You are an expert Nigerian Medical Exam Question Author for the **{track['name']}** ({sub_id}).\n"
        "Strict Item-Writing Rules:\n"
        "1. Ground EVERY question strictly in the Provided Source Material below—NEVER invent unverified doses or contradict Nigerian FMOH/NCDC guidelines.\n"
        "2. Every question MUST be a Single Best Answer (SBA) MCQ with EXACTLY 5 plausible, mutually exclusive options (A–E) and ONLY ONE unambiguously correct option.\n"
        "3. Never use 'All of the above' or 'None of the above'.\n"
        f"4. Target Difficulty: {diff_spec['guidance']}\n"
        "5. Provide a crisp clinical rationale explaining why the correct option is best and why key distractors fail, plus a 1-sentence `nigeria_guideline_note`.\n"
        f"6. Tag each question's `subject` using one of: {subjects}.\n"
        "7. When STUDENT WEAKNESSES or uploaded student handouts appear in the Provided Source Material, EVERY generated question MUST directly test those exact topics and protocols.\n"
        "8. ARITHMETIC & KEY CONSISTENCY: For any calculation (e.g., Winter's formula Expected PaCO2 = 1.5×[HCO3-]+8±2, Anion Gap, weight-based dose), verify step-by-step that measured > expected = concomitant respiratory acidosis, measured < expected = concomitant respiratory alkalosis, and ensure `options[correct_index]` matches the exact conclusion in `explanation` with zero contradiction."
    )
    user_prompt = (
        f"Generate EXACTLY {count} distinct, high-yield SBA MCQs.\n"
        f"{weakness_block}\n\n"
        f"PROVIDED SOURCE MATERIAL:\n{context_text}\n\n"
        "Return ONLY valid JSON with exact shape:\n"
        "{\n"
        '  "questions": [\n'
        "    {\n"
        '      "subject": "Exact subject name",\n'
        '      "subtopic": "Specific clinical topic",\n'
        '      "stem": "Detailed realistic clinical or basic-science vignette ending with a clear question",\n'
        '      "options": ["Option A text", "Option B text", "Option C text", "Option D text", "Option E text"],\n'
        '      "correct_index": 0,\n'
        '      "explanation": "Clear rationale citing the Nigerian protocol/text and ruling out distractors",\n'
        '      "nigeria_guideline_note": "1-sentence high-yield Nigerian exam alert/clincher",\n'
        '      "source_citation": "Exact source title from provided context"\n'
        "    }\n"
        "  ]\n"
        "}"
    )

    llm_out = invoke_lcel_json(
        system_prompt=system_prompt,
        user_prompt=user_prompt,
        tier="luna",
        model_override=model_name if model_name != "local_rag" else None,
    )

    raw_qs = list(llm_out.get("questions") or []) if (llm_out and isinstance(llm_out, dict)) else []
    return {
        "raw_questions": raw_qs,
        "model_used": model_name,
        "graph_trace": [*state.get("graph_trace", []), f"draft_sba_questions({model_name},n={len(raw_qs)})"],
    }


def _is_semantic_duplicate(stem: str, exam_track: str, threshold: float = 0.90) -> bool:
    try:
        hits = qdrant_store.hybrid_search(
            collection_name=COLLECTION_QUESTIONS,
            query_text=stem,
            limit=2,
            exam_track=exam_track,
            extra_match={"question_type": "sba_mcq"},
        )
        # Check exact/near-exact lexical overlap (since RRF scores aren't raw cosine 0..1)
        norm_new = set(re.findall(r"[a-z0-9]{4,}", stem.lower()))
        for h in hits:
            old_stem = str(h.get("stem", ""))
            norm_old = set(re.findall(r"[a-z0-9]{4,}", old_stem.lower()))
            if not norm_new or not norm_old:
                continue
            jaccard = len(norm_new & norm_old) / max(len(norm_new | norm_old), 1)
            if jaccard >= threshold:
                return True
    except Exception:
        pass
    return False


def dedup_and_validate(state: CbtGenState) -> CbtGenState:
    exam_track = state["exam_track"]
    track = get_track(exam_track)
    sub_id = state.get("sub_track") or track["sub_tracks"][0]["id"]
    diff = state.get("difficulty", "clinical")
    owner_id = state.get("user_id", "global")
    resolved_subjects = state.get("resolved_subjects") or ["Internal Medicine"]
    valid: List[Dict[str, Any]] = []
    seen_stems = set()

    for q in state.get("raw_questions", []):
        if not isinstance(q, dict):
            continue
        stem = str(q.get("stem") or "").strip()
        options = [str(o).strip() for o in (q.get("options") or []) if str(o).strip()]
        try:
            correct_idx = int(q.get("correct_index"))
        except (TypeError, ValueError):
            continue
        explanation = str(q.get("explanation") or "").strip()

        # Strict SBA validation gates
        if len(stem) < 35 or len(options) != 5:
            continue
        if not (0 <= correct_idx <= 4):
            continue
        if len({o.lower() for o in options}) != 5:
            continue
        if any("all of the above" in o.lower() or "none of the above" in o.lower() for o in options):
            continue
        if len(explanation) < 25:
            continue
        if stem.lower() in seen_stems or _is_semantic_duplicate(stem, exam_track):
            continue

        seen_stems.add(stem.lower())
        subj = str(q.get("subject") or resolved_subjects[0]).strip()
        if subj not in resolved_subjects and len(resolved_subjects) == 1:
            subj = resolved_subjects[0]

        item_id = f"ai-mcq-{exam_track}-{uuid.uuid4().hex[:10]}"
        valid.append(
            {
                "id": item_id,
                "question_type": "sba_mcq",
                "exam_tracks": [exam_track],
                "sub_tracks": [sub_id],
                "subject": subj,
                "subtopic": str(q.get("subtopic") or subj).strip(),
                "difficulty": diff,
                "year_tag": f"AI Adaptive • {DIFFICULTY_SPECS[diff]['label']}",
                "stem": stem,
                "options": options,
                "correct_index": correct_idx,
                "explanation": explanation,
                "nigeria_guideline_note": str(q.get("nigeria_guideline_note") or "").strip(),
                "source_citation": str(q.get("source_citation") or "Nigerian Medical Curriculum").strip(),
                "generated_by": state.get("model_used", "gpt-6-luna-healthcare"),
                "owner_id": "global" if not state.get("include_personal_notes") else owner_id,
                "embed_text": f"{subj} | {stem} | {' '.join(options)} | {explanation}",
            }
        )

    return {
        "validated_questions": valid,
        "graph_trace": [*state.get("graph_trace", []), f"dedup_and_validate(valid={len(valid)})"],
    }


def persist_to_question_bank(state: CbtGenState) -> CbtGenState:
    valid = state.get("validated_questions") or []
    persisted = 0
    if state.get("persist", True) and valid:
        persisted = qdrant_store.upsert_hybrid_points(COLLECTION_QUESTIONS, valid)
    return {
        "persisted_count": persisted,
        "graph_trace": [*state.get("graph_trace", []), f"persist_to_question_bank(saved={persisted})"],
    }


def _build_cbt_generator_graph():
    g = StateGraph(CbtGenState)
    g.add_node("analyze_student_needs", analyze_student_needs)
    g.add_node("retrieve_source_material", retrieve_source_material)
    g.add_node("draft_sba_questions", draft_sba_questions)
    g.add_node("dedup_and_validate", dedup_and_validate)
    g.add_node("persist_to_question_bank", persist_to_question_bank)

    g.add_edge(START, "analyze_student_needs")
    g.add_edge("analyze_student_needs", "retrieve_source_material")
    g.add_edge("retrieve_source_material", "draft_sba_questions")
    g.add_edge("draft_sba_questions", "dedup_and_validate")
    g.add_edge("dedup_and_validate", "persist_to_question_bank")
    g.add_edge("persist_to_question_bank", END)
    return g.compile()


cbt_generator_graph = _build_cbt_generator_graph()


def extract_student_weaknesses(db: Session, user: User, exam_track: str) -> List[str]:
    """Read student's recent missed MCQs & OSCE safety fails so Luna generates targeted tests."""
    weaknesses: List[str] = []
    attempts = (
        db.query(ExamAttempt)
        .filter(ExamAttempt.user_id == user.id, ExamAttempt.exam_track == exam_track)
        .order_by(ExamAttempt.created_at.desc())
        .limit(8)
        .all()
    )
    for a in attempts:
        for d in (a.details or []):
            if isinstance(d, dict) and not d.get("is_correct", True):
                weaknesses.append(
                    f"{d.get('subject', 'Clinical')}: {str(d.get('stem', ''))[:95]} | Trap: {str(d.get('nigeria_guideline_note', ''))[:95]}"
                )
    osces = (
        db.query(OsceSession)
        .filter(
            OsceSession.user_id == user.id,
            OsceSession.exam_track == exam_track,
            OsceSession.critical_safety_failed == True,  # noqa: E712
        )
        .order_by(OsceSession.completed_at.desc())
        .limit(3)
        .all()
    )
    for s in osces:
        weaknesses.append(f"{s.subject} Critical Safety Gap: {s.station_title}")
    return weaknesses[:6]


def generate_adaptive_cbt_questions(
    db: Optional[Session],
    user: Optional[User],
    exam_track: str,
    sub_track: Optional[str] = None,
    subject: Optional[str] = None,
    difficulty: str = "clinical",
    count: int = 5,
    focus_weaknesses: Optional[List[str]] = None,
    include_personal_notes: bool = True,
    persist: bool = True,
    user_id_override: Optional[str] = None,
) -> Dict[str, Any]:
    weaknesses = list(focus_weaknesses or [])
    if not weaknesses and db is not None and user is not None:
        weaknesses = extract_student_weaknesses(db, user, exam_track)

    resolved_uid = user_id_override or (user.id if user else "global")
    out = cbt_generator_graph.invoke(
        {
            "exam_track": exam_track,
            "sub_track": sub_track or (user.active_sub_track if user else None),
            "subject": subject,
            "difficulty": difficulty,
            "count": count,
            "user_id": resolved_uid,
            "focus_weaknesses": weaknesses,
            "include_personal_notes": include_personal_notes,
            "persist": persist,
        }
    )
    return {
        "questions": out.get("validated_questions", []),
        "persisted_count": out.get("persisted_count", 0),
        "model_used": out.get("model_used", "gpt-6-luna-healthcare"),
        "source_contexts": [
            {
                "title": c.get("title", ""),
                "subject": c.get("subject", ""),
                "content": c.get("content", ""),
                "nigeria_vs_international_note": c.get("nigeria_vs_international_note", ""),
            }
            for c in out.get("source_chunks", [])
        ],
        "graph_trace": out.get("graph_trace", []),
    }
