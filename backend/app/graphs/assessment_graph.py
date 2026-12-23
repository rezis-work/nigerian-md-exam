"""
LangGraph Assessment Workflows for MBBS MEQ/Essay Grading & Deep RAG MCQ Explanations
with Smart Sol / Luna Model Routing:
  - MBBS MEQ / Essay Grading -> Sol (gpt-6.2-sol-healthcare)
  - Hard/Primary MCQ Explain -> Sol (gpt-6.2-sol-healthcare)
  - Standard MCQ Explain     -> Luna (gpt-6-luna-healthcare)
"""
import re
from typing import Any, Dict, List, Optional, TypedDict

from langgraph.graph import END, START, StateGraph

from app.graphs.rag_graph import rag_retrieval_graph
from app.services.langchain_components import (
    invoke_lcel_json,
    invoke_lcel_text,
    select_model_for_task,
)


def _norm(text: str) -> str:
    return re.sub(r"\s+", " ", (text or "").lower()).strip()


def _keyword_hit(text: str, keywords: List[str]) -> bool:
    hay = _norm(text)
    return any(_norm(kw) in hay for kw in keywords)


class MeqGradeState(TypedDict, total=False):
    case: Dict[str, Any]
    answers: Dict[str, str]
    user_id: str
    citations: List[Dict[str, Any]]
    guideline_context: str
    part_results: List[Dict[str, Any]]
    earned_marks: int
    total_marks: int
    model_used: str
    final_result: Dict[str, Any]
    graph_trace: List[str]


def retrieve_guideline_grounding(state: MeqGradeState) -> MeqGradeState:
    case = state["case"]
    tracks = case.get("exam_tracks") or ["mbbs"]
    rag_out = rag_retrieval_graph.invoke(
        {
            "question": f"{case.get('subject', '')} {case.get('title', '')} {case.get('vignette', '')}",
            "exam_track": tracks[0],
            "user_id": state["user_id"],
            "subject": case.get("subject"),
            "include_personal": True,
            "limit": 3,
        }
    )
    cites = [
        {"title": c.get("title"), "authority_label": c.get("authority_label")}
        for c in rag_out.get("citations", [])
    ]
    ctx = "\n".join(f"- {c.get('title')}: {c.get('snippet')}" for c in rag_out.get("citations", []))
    return {
        "citations": cites,
        "guideline_context": ctx,
        "graph_trace": [*state.get("graph_trace", []), "retrieve_guideline_grounding(qdrant)"],
    }


def evaluate_marking_scheme(state: MeqGradeState) -> MeqGradeState:
    case = state["case"]
    answers = state.get("answers", {})
    parts = case.get("parts", [])
    tier, model_name, _ = select_model_for_task("meq_grade", exam_track="mbbs")

    part_results: List[Dict[str, Any]] = []
    total_marks = 0
    earned_marks = 0

    for part in parts:
        pid = part["id"]
        student_ans = (answers.get(pid) or "").strip()
        marking_points = part.get("marking_points", [])
        part_max = sum(mp.get("marks", 1) for mp in marking_points) or 1
        total_marks += part_max

        llm_part = None
        if student_ans and tier != "local_rag":
            mp_text = "\n".join(f"- {mp['id']} ({mp['marks']}m): {mp['point']}" for mp in marking_points)
            llm_part = invoke_lcel_json(
                system_prompt=(
                    "You are a Nigerian MBBS External Examiner grading a Modified Essay Question (MEQ) strictly "
                    "against the marking scheme and FMOH/Nigerian guidelines."
                ),
                user_prompt=(
                    f"Case Vignette: {case.get('vignette')}\n"
                    f"Question Part: {part['prompt']}\n"
                    f"Marking Scheme:\n{mp_text}\n"
                    f"Nigerian Reference Context:\n{state.get('guideline_context', '')}\n\n"
                    f"Student Answer:\n{student_ans}\n\n"
                    'Return JSON: {"results":[{"id":"...","awarded":true/false}],"feedback":"1-2 sentences"}'
                ),
                tier=tier,
                model_override=model_name,
            )

        llm_map = {r["id"]: r for r in (llm_part.get("results", []) if llm_part else [])}
        matched_points: List[Dict[str, Any]] = []
        part_earned = 0
        for mp in marking_points:
            if mp["id"] in llm_map:
                awarded = bool(llm_map[mp["id"]].get("awarded", False))
            else:
                awarded = _keyword_hit(student_ans, mp.get("keywords", [])) if student_ans else False
            if awarded:
                part_earned += mp.get("marks", 1)
            matched_points.append(
                {
                    "id": mp["id"],
                    "point": mp["point"],
                    "marks": mp.get("marks", 1),
                    "awarded": awarded,
                }
            )

        earned_marks += part_earned
        part_pct = round((part_earned / part_max) * 100.0, 1)
        part_results.append(
            {
                "part_id": pid,
                "prompt": part["prompt"],
                "student_answer": student_ans,
                "earned_marks": part_earned,
                "max_marks": part_max,
                "score_percent": part_pct,
                "marking_points": matched_points,
                "model_answer": part.get("model_answer", ""),
                "feedback": (llm_part.get("feedback") if llm_part else None)
                or (
                    "Strong structured answer hitting key marking scheme buzzwords."
                    if part_pct >= 65
                    else "Review the missed high-yield marking points below to secure full MB marks."
                ),
            }
        )

    return {
        "part_results": part_results,
        "earned_marks": earned_marks,
        "total_marks": total_marks,
        "model_used": model_name,
        "graph_trace": [*state.get("graph_trace", []), f"evaluate_marking_scheme({model_name})"],
    }


def compute_mbbs_band(state: MeqGradeState) -> MeqGradeState:
    case = state["case"]
    earned = state.get("earned_marks", 0)
    total = state.get("total_marks", 1) or 1
    pct = round((earned / total) * 100.0, 1)
    trace = [*state.get("graph_trace", []), "compute_mbbs_band"]

    return {
        "final_result": {
            "case_id": case.get("id") or case.get("item_id"),
            "title": case.get("title"),
            "subject": case.get("subject"),
            "earned_marks": earned,
            "total_marks": total,
            "score_percent": pct,
            "passed": pct >= 50.0,
            "grade_band": "Distinction" if pct >= 70 else ("Pass" if pct >= 50 else "Fail (Resit Risk)"),
            "parts": state.get("part_results", []),
            "citations": state.get("citations", []),
            "model_used": state.get("model_used", "local_rag"),
            "orchestrator": "langgraph",
            "graph_trace": trace,
        },
        "graph_trace": trace,
    }


def _build_meq_grade_graph():
    g = StateGraph(MeqGradeState)
    g.add_node("retrieve_guideline_grounding", retrieve_guideline_grounding)
    g.add_node("evaluate_marking_scheme", evaluate_marking_scheme)
    g.add_node("compute_mbbs_band", compute_mbbs_band)
    g.add_edge(START, "retrieve_guideline_grounding")
    g.add_edge("retrieve_guideline_grounding", "evaluate_marking_scheme")
    g.add_edge("evaluate_marking_scheme", "compute_mbbs_band")
    g.add_edge("compute_mbbs_band", END)
    return g.compile()


class McqExplainState(TypedDict, total=False):
    question: Dict[str, Any]
    chosen_index: Optional[int]
    user_id: str
    citations: List[Dict[str, Any]]
    nigeria_guideline_alerts: List[str]
    explanation: str
    model_used: str
    graph_trace: List[str]


def retrieve_mcq_guidelines(state: McqExplainState) -> McqExplainState:
    q = state["question"]
    tracks = q.get("exam_tracks") or ["mdcn"]
    rag_out = rag_retrieval_graph.invoke(
        {
            "question": f"{q.get('subject', '')} {q.get('stem', '')} {q.get('explanation', '')}",
            "exam_track": tracks[0],
            "user_id": state["user_id"],
            "subject": q.get("subject"),
            "include_personal": True,
            "limit": 3,
        }
    )
    alerts = list(rag_out.get("nigeria_guideline_alerts", []))
    if q.get("nigeria_guideline_note") and q["nigeria_guideline_note"] not in alerts:
        alerts.insert(0, q["nigeria_guideline_note"])
    return {
        "citations": rag_out.get("citations", []),
        "nigeria_guideline_alerts": alerts,
        "graph_trace": [*state.get("graph_trace", []), "retrieve_mcq_guidelines(qdrant)"],
    }


def synthesize_mcq_explanation(state: McqExplainState) -> McqExplainState:
    q = state["question"]
    chosen_index = state.get("chosen_index")
    correct_idx = int(q.get("correct_index", 0))
    options = q.get("options", [])
    correct_opt = options[correct_idx] if 0 <= correct_idx < len(options) else ""
    chosen_opt = options[chosen_index] if (chosen_index is not None and 0 <= chosen_index < len(options)) else None
    citations = state.get("citations", [])

    # Hard questions & Primaries -> Sol; standard/easy questions -> Luna
    pref = "sol" if (q.get("difficulty") == "hard" or "primaries" in (q.get("exam_tracks") or [])) else "luna"
    tier, model_name, _ = select_model_for_task(
        task_type="mcq_explain",
        exam_track=(q.get("exam_tracks") or ["mdcn"])[0],
        preferred_tier=pref,
    )

    context = "\n".join(f"[{c['index']}] {c['title']}: {c['snippet']}" for c in citations)
    llm_text = invoke_lcel_text(
        system_prompt="You are a Nigerian medical exam tutor explaining a past/mock MCQ accurately with citations and clean Markdown.",
        user_prompt=(
            f"Question: {q.get('stem')}\nOptions: {options}\n"
            f"Correct Answer: {correct_opt}\nStudent Selected: {chosen_opt or 'Not answered'}\n"
            f"Base Rationale: {q.get('explanation')}\nRetrieved Nigerian Guidelines:\n{context}\n\n"
            "Write a crisp, exam-focused explanation: (1) Why the correct option is best under Nigerian exam standards [with citations], "
            "(2) Why the student's chosen distractor (if wrong) fails, and (3) One high-yield clincher."
        ),
        tier=tier,
        model_override=model_name if tier != "local_rag" else None,
    )

    if llm_text:
        exp = llm_text
    else:
        exp = q.get("explanation", "")
        if chosen_opt and chosen_index != correct_idx:
            exp = f"You selected **{chosen_opt}**, whereas the single best answer is **{correct_opt}**.\n\n" + exp
        model_name = "local_rag"

    return {
        "explanation": exp,
        "model_used": model_name,
        "graph_trace": [*state.get("graph_trace", []), f"synthesize_mcq_explanation({model_name})"],
    }


def _build_mcq_explain_graph():
    g = StateGraph(McqExplainState)
    g.add_node("retrieve_mcq_guidelines", retrieve_mcq_guidelines)
    g.add_node("synthesize_mcq_explanation", synthesize_mcq_explanation)
    g.add_edge(START, "retrieve_mcq_guidelines")
    g.add_edge("retrieve_mcq_guidelines", "synthesize_mcq_explanation")
    g.add_edge("synthesize_mcq_explanation", END)
    return g.compile()


meq_grade_graph = _build_meq_grade_graph()
mcq_explain_graph = _build_mcq_explain_graph()


class SpotterGradeState(TypedDict, total=False):
    spotter: Dict[str, Any]
    student_answer: str
    result: Dict[str, Any]
    graph_trace: List[str]


def evaluate_spotter_with_luna(state: SpotterGradeState) -> SpotterGradeState:
    spotter = state["spotter"]
    student_answer = (state.get("student_answer") or "").strip()
    keywords = spotter.get("answer_keywords", [])
    matched_kw = [kw for kw in keywords if _norm(kw) in _norm(student_answer)]
    kw_ratio = len(matched_kw) / max(len(keywords), 1)

    tier, model_name, _ = select_model_for_task(
        task_type="mcq_explain",
        exam_track=(spotter.get("exam_tracks") or ["mdcn"])[0],
        preferred_tier="luna",
    )

    llm_grade = None
    if student_answer and tier != "local_rag":
        prompts_text = "\n".join(spotter.get("prompts", []))
        findings_text = "\n".join(f"- {f}" for f in spotter.get("key_findings", []))
        llm_grade = invoke_lcel_json(
            system_prompt=(
                "You are a senior Nigerian MDCN & MBBS Picture Test / OSPE External Examiner grading a candidate's "
                "written response to a visual clinical station.\n"
                "Rules:\n"
                "1. Credit medically accurate synonyms and standard Nigerian/British clinical terminology.\n"
                "2. Evaluate how well the candidate answered ALL numbered station prompts.\n"
                "3. CRITICAL SAFETY RULE: If the candidate explicitly recommends a CONTRAINDICATED or dangerous intervention "
                "for this station (e.g., Oxytocin in obstructed labour, LP before CT in papilloedema, oral Iron/IV bolus/frusemide in Phase 1 SAM, "
                "urethral catheterization with blood at meatus, Verapamil in VT, Nitrates in RV inferior STEMI), set "
                "`critical_safety_warning` to a concise alert and cap `score_percent` <= 40 and `passed` = false.\n"
                "4. Pass threshold is >= 50% with no critical safety violation."
            ),
            user_prompt=(
                f"Station: {spotter.get('title')} ({spotter.get('subject')} | {spotter.get('modality')})\n"
                f"Clinical Stem: {spotter.get('clinical_stem')}\n"
                f"Station Prompts:\n{prompts_text}\n\n"
                f"Model Answer:\n{spotter.get('answer')}\n"
                f"Key Findings:\n{findings_text}\n"
                f"Management / Significance: {spotter.get('management_or_significance', '')}\n"
                f"Nigeria Exam Trap: {spotter.get('nigeria_exam_trap', '')}\n\n"
                f"CANDIDATE ANSWER:\n{student_answer}\n\n"
                "Return ONLY valid JSON:\n"
                "{\n"
                '  "score_percent": 0,\n'
                '  "passed": true,\n'
                '  "matched_concepts": ["short phrase 1", "short phrase 2"],\n'
                '  "missed_concepts": ["missed item 1"],\n'
                '  "examiner_feedback": "1-2 crisp sentences of clinical examiner feedback",\n'
                '  "critical_safety_warning": ""\n'
                "}"
            ),
            tier="luna",
            model_override=model_name if tier != "local_rag" else None,
        )

    if llm_grade and isinstance(llm_grade, dict) and "score_percent" in llm_grade:
        score = round(max(0.0, min(100.0, float(llm_grade.get("score_percent", 0.0)))), 1)
        safety_warn = (llm_grade.get("critical_safety_warning") or "").strip()
        if safety_warn:
            score = min(score, 40.0)
        passed = bool(llm_grade.get("passed", score >= 50.0)) and (score >= 50.0) and not bool(safety_warn)
        matched = list(llm_grade.get("matched_concepts") or matched_kw)
        missed = list(llm_grade.get("missed_concepts") or [])
        feedback = str(llm_grade.get("examiner_feedback") or "").strip()
        used = model_name
    else:
        passed = kw_ratio >= 0.4 or (_norm(spotter.get("answer", "")) in _norm(student_answer) and bool(student_answer))
        score = round(min(100.0, max(kw_ratio * 100.0, 100.0 if passed else 0.0)), 1)
        matched = matched_kw
        missed = [kw for kw in keywords if kw not in matched_kw][:4]
        feedback = (
            "Accurate identification hitting core MDCN marking points."
            if passed
            else "Review the visual diagnosis, anatomical/pathological landmark, and first-line Nigerian management below."
        )
        safety_warn = ""
        used = "keyword_fallback"

    return {
        "result": {
            "spotter_id": spotter.get("id") or spotter.get("item_id"),
            "title": spotter.get("title", ""),
            "subject": spotter.get("subject", "Clinical"),
            "modality": spotter.get("modality", "clinical"),
            "is_correct": passed,
            "score_percent": score,
            "matched_keywords": matched,
            "missed_concepts": missed,
            "examiner_feedback": feedback,
            "critical_safety_warning": safety_warn,
            "expected_answer": spotter.get("answer"),
            "key_findings": spotter.get("key_findings", []),
            "management_or_significance": spotter.get("management_or_significance", ""),
            "nigeria_exam_trap": spotter.get("nigeria_exam_trap", ""),
            "differentials": spotter.get("differentials", []),
            "model_used": used,
        },
        "graph_trace": [*state.get("graph_trace", []), f"evaluate_spotter_with_luna({used})"],
    }


def _build_spotter_grade_graph():
    g = StateGraph(SpotterGradeState)
    g.add_node("evaluate_spotter_with_luna", evaluate_spotter_with_luna)
    g.add_edge(START, "evaluate_spotter_with_luna")
    g.add_edge("evaluate_spotter_with_luna", END)
    return g.compile()


spotter_grade_graph = _build_spotter_grade_graph()

