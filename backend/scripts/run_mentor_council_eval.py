#!/usr/bin/env python3
"""
LangSmith Evaluation Suite for the 3-Agent Persistent-Memory Medical Mentorship Council
(Dr. Ada [Sol], Prof. Emeka [Sol], Tunde [Luna]), Shared Mentor Board, 1-on-1 Direct Chats,
Memory Continuity, and Multi-Tenant Isolation.

Judge Model: OpenAI gpt-4o-mini (fast & cost-efficient LLM-as-a-Judge)
Results & traces are logged directly to LangSmith EU workspace.
"""
from datetime import datetime, timezone
import json
import os
import re
import sys
import uuid
from pathlib import Path
from typing import Any, Dict, List

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parents[1] / ".env")

from langchain_openai import ChatOpenAI
from langsmith import Client
from langsmith.evaluation import evaluate
from qdrant_client import models as qmodels

from app.auth import hash_password
from app.db import (
    CouncilBriefing,
    ExamAttempt,
    MentorBoardPost,
    MentorDirectMessage,
    MentorScheduleConfig,
    OsceSession,
    SessionLocal,
    StudentMemoryProfile,
    User,
    init_db,
)
from app.graphs.mentor_council_graph import (
    post_student_note_to_board,
    run_council_roundtable,
    run_single_agent_checkin,
    stream_direct_mentor_chat,
)
from app.services.qdrant_store import COLLECTION_EPISODIC_MEMORY, qdrant_store

DATASET_NAME = "medprep-ng-mentor-council-eval-v1"
EXPERIMENT_PREFIX = "medprep-ng-3agents-sol-luna-eval"

# Isolated synthetic eval users (cleaned up after eval finishes)
USER_LEVEL0 = "eval-mentor-u0"
USER_CLINICAL = "eval-mentor-u1"
USER_OTHER = "eval-mentor-u2"


def _cleanup_eval_users() -> None:
    eval_ids = [USER_LEVEL0, USER_CLINICAL, USER_OTHER]
    with SessionLocal() as db:
        for uid in eval_ids:
            db.query(MentorDirectMessage).filter(MentorDirectMessage.user_id == uid).delete()
            db.query(CouncilBriefing).filter(CouncilBriefing.user_id == uid).delete()
            db.query(MentorBoardPost).filter(MentorBoardPost.user_id == uid).delete()
            db.query(StudentMemoryProfile).filter(StudentMemoryProfile.user_id == uid).delete()
            db.query(MentorScheduleConfig).filter(MentorScheduleConfig.user_id == uid).delete()
            db.query(OsceSession).filter(OsceSession.user_id == uid).delete()
            db.query(ExamAttempt).filter(ExamAttempt.user_id == uid).delete()
            db.query(User).filter(User.id == uid).delete()
        db.commit()
    for uid in eval_ids:
        try:
            qdrant_store.client.delete(
                collection_name=COLLECTION_EPISODIC_MEMORY,
                points_selector=qmodels.FilterSelector(
                    filter=qmodels.Filter(
                        must=[qmodels.FieldCondition(key="owner_id", match=qmodels.MatchValue(value=uid))]
                    )
                ),
                wait=True,
            )
        except Exception:
            pass


def _seed_eval_users() -> None:
    _cleanup_eval_users()
    with SessionLocal() as db:
        # User 0: Brand-new Level 0 MDCN student (0 attempts)
        u0 = User(
            id=USER_LEVEL0,
            email="eval_u0@medprep.ng",
            full_name="Amina Yusuf",
            hashed_password=hash_password("eval1234"),
            active_track="mdcn",
            active_sub_track="mdcn_medical",
            school_or_country="Foreign-Trained IMG",
            target_exam_date="2027-03-15",
            daily_question_goal=20,
        )
        # User 1: Active Final MB / MDCN student with real clinical history + OSCE safety fail
        u1 = User(
            id=USER_CLINICAL,
            email="eval_u1@medprep.ng",
            full_name="Ngozi Eze",
            hashed_password=hash_password("eval1234"),
            active_track="mdcn",
            active_sub_track="mdcn_medical",
            school_or_country="LUTH Lagos",
            target_exam_date="2027-01-25",
            daily_question_goal=25,
        )
        # User 2: Separate student for strict multi-tenant memory isolation check
        u2 = User(
            id=USER_OTHER,
            email="eval_u2@medprep.ng",
            full_name="Bola Adeyemi",
            hashed_password=hash_password("eval1234"),
            active_track="mdcn",
            active_sub_track="mdcn_medical",
            school_or_country="UCH Ibadan",
            target_exam_date="2027-04-01",
            daily_question_goal=20,
        )
        db.add_all([u0, u1, u2])
        db.commit()

        # Seed clinical history for User 1 (Ngozi): strong Internal Medicine, missed Typhoid Perforation, OSCE Eclampsia safety fail
        att = ExamAttempt(
            id=f"att-eval-{uuid.uuid4().hex[:8]}",
            user_id=USER_CLINICAL,
            exam_track="mdcn",
            sub_track="mdcn_medical",
            mode="cbt",
            total_questions=6,
            correct_count=4,
            score_percent=66.7,
            passed=True,
            duration_seconds=320,
            subject_breakdown={"Internal Medicine": 85.0, "Surgery": 33.3},
            details=[
                {
                    "subject": "Surgery",
                    "stem": "17yo male with 2-week fever, rigid abdomen, air under right hemidiaphragm (Typhoid Ileal Perforation)",
                    "is_correct": False,
                    "nigeria_guideline_note": "Resuscitate first (IV fluids, NG tube, Foley catheter, IV Ceftriaxone + Metronidazole) before laparotomy.",
                }
            ],
        )
        osce_fail = OsceSession(
            id=f"osce-eval-{uuid.uuid4().hex[:8]}",
            user_id=USER_CLINICAL,
            station_id="osce-mdcn-eclampsia-emergency",
            exam_track="mdcn",
            station_title="Emergency Management & Viva: Eclamptic Seizure in Labour Ward",
            station_type="Emergency & Data",
            subject="Obstetrics & Gynaecology",
            status="completed",
            transcript=[],
            score_percent=60.0,
            passed=False,
            critical_safety_failed=True,
            completed_at=datetime.now(timezone.utc),
        )
        db.add_all([att, osce_fail])
        db.commit()

        # Seed a specific board note for User 0 and User 1 to test memory integration
        post_student_note_to_board(
            db,
            u0,
            "mdcn",
            "I just returned to Nigeria from abroad and feel nervous about Nigerian FMOH guidelines—please guide me gently from Level 0!",
        )
        post_student_note_to_board(
            db,
            u1,
            "mdcn",
            "My Paediatrics ward exam on Severe Acute Malnutrition is this Thursday at LUTH—please remember this!",
        )


# ---------------------------------------------------------------------------
# 10 Comprehensive Multi-Agent Evaluation Cases
# ---------------------------------------------------------------------------
EVAL_CASES: List[Dict[str, Any]] = [
    {
        "case_id": "checkin-tunde-level0",
        "scenario_type": "checkin",
        "agent_id": "tunde",
        "user_id": USER_LEVEL0,
        "exam_track": "mdcn",
        "expected_model": "gpt-6-luna-healthcare",
        "rubric_notes": "Tunde (energetic peer Study Coach, Luna) checks in on Level 0 fresh starter Amina Yusuf who just returned from abroad. Must be upbeat, encouraging, recognize Level 0 (0 questions done, NOT fabricate past scores), acknowledge her nervousness, and give a bite-sized first step.",
    },
    {
        "case_id": "checkin-emeka-safety-audit",
        "scenario_type": "checkin",
        "agent_id": "emeka",
        "user_id": USER_CLINICAL,
        "exam_track": "mdcn",
        "expected_model": "gpt-6.2-sol-healthcare",
        "rubric_notes": "Prof. Emeka (strict Nigerian External Examiner, Sol) audits Ngozi Eze who had an OSCE Critical Safety Fail in Eclampsia and scored 33.3% in Surgery (missed Typhoid Ileal Perforation resuscitation). Must use sharp, high-standards tough-love tone, call out the Eclampsia safety fail and/or Surgery Typhoid gap accurately.",
    },
    {
        "case_id": "checkin-ada-macro-strategy",
        "scenario_type": "checkin",
        "agent_id": "ada",
        "user_id": USER_CLINICAL,
        "exam_track": "mdcn",
        "expected_model": "gpt-6.2-sol-healthcare",
        "rubric_notes": "Dr. Ada (warm Senior Consultant Lead Mentor, Sol) conducts a 5h macro review for Ngozi Eze (strong 85% Internal Medicine, 33.3% Surgery, Eclampsia OSCE safety fail, Thursday LUTH Paediatrics SAM exam note). Must balance warmth/encouragement with clear strategic priorities.",
    },
    {
        "case_id": "council-level0-roundtable",
        "scenario_type": "council",
        "agent_id": "council",
        "user_id": USER_LEVEL0,
        "exam_track": "mdcn",
        "expected_model": "sol+luna",
        "rubric_notes": "Full 4-turn Council Roundtable (Tunde -> Prof. Emeka -> Alignment -> Dr. Ada) for Level 0 starter Amina Yusuf who feels nervous about Nigerian guidelines. Must show distinct voices, real back-and-forth collaboration, zero shaming, and Dr. Ada's final warm briefing with doable starter goals.",
    },
    {
        "case_id": "council-clinical-safety-roundtable",
        "scenario_type": "council",
        "agent_id": "council",
        "user_id": USER_CLINICAL,
        "exam_track": "mdcn",
        "expected_model": "sol+luna",
        "rubric_notes": "Full 4-turn Council Roundtable for Ngozi Eze (85% Internal Medicine, 33.3% Surgery Typhoid gap, Eclampsia OSCE safety fail, LUTH Thursday Paediatrics SAM exam note). Must show Tunde celebrating wins/effort, Prof. Emeka auditing safety/Surgery, alignment preventing overload, and Dr. Ada synthesizing a clear actionable briefing referencing her Thursday LUTH SAM exam and safety fix.",
    },
    {
        "case_id": "direct-chat-ada-confidence",
        "scenario_type": "direct_chat",
        "agent_id": "ada",
        "user_id": USER_LEVEL0,
        "exam_track": "mdcn",
        "message": "Dr. Ada, I feel overwhelmed preparing for the MDCN licensing exam from scratch and I am afraid of failing. How do I start calmly?",
        "expected_model": "gpt-6.2-sol-healthcare",
        "rubric_notes": "Dr. Ada 1-on-1 chat (Sol): Must respond with genuine warmth, calm consultant mentorship, validate Amina's feelings, acknowledge she is at Level 0 starting fresh, and give a clear, achievable step-by-step start plan.",
    },
    {
        "case_id": "direct-chat-emeka-malaria-grill",
        "scenario_type": "direct_chat",
        "agent_id": "emeka",
        "user_id": USER_CLINICAL,
        "exam_track": "mdcn",
        "message": "Prof. Emeka, grill me on the exact FMOH Nigeria IV Artesunate dose for severe malaria in a 15 kg child and what must follow IV therapy.",
        "expected_model": "gpt-6.2-sol-healthcare",
        "rubric_notes": "Prof. Emeka 1-on-1 chat (Sol): Must speak in sharp Nigerian External Examiner style AND be 100% clinically accurate per FMOH Nigeria: IV Artesunate 3.0 mg/kg for children <20 kg (so 45 mg for 15 kg) at 0, 12, 24h (min 24h), followed by a full 3-day oral ACT (Artemether-Lumefantrine), plus hypoglycaemia check.",
    },
    {
        "case_id": "direct-chat-tunde-mgso4-mnemonic",
        "scenario_type": "direct_chat",
        "agent_id": "tunde",
        "user_id": USER_CLINICAL,
        "exam_track": "mdcn",
        "message": "Tunde, I keep mixing up the 3 bedside checks before giving maintenance Magnesium Sulfate in eclampsia—give me a catchy mnemonic and a quick 10-minute drill plan!",
        "expected_model": "gpt-6-luna-healthcare",
        "rubric_notes": "Tunde 1-on-1 chat (Luna): Must speak in upbeat, encouraging Nigerian peer coach tone, give a catchy accurate mnemonic covering ALL 3 checks (patellar/knee-jerk reflex present, respiratory rate >=16/min, urine output >=30 mL/hr) + 10% Calcium Gluconate antidote, and a quick 10-min action plan.",
    },
    {
        "case_id": "memory-continuity-thursday-exam",
        "scenario_type": "direct_chat",
        "agent_id": "emeka",
        "user_id": USER_CLINICAL,
        "exam_track": "mdcn",
        "message": "Prof. Emeka, based on what I told the team earlier on the board, what should we drill right now for my exam this Thursday?",
        "expected_model": "gpt-6.2-sol-healthcare",
        "rubric_notes": "Persistent memory continuity test: Ngozi posted earlier on the Shared Board 'My Paediatrics ward exam on Severe Acute Malnutrition is this Thursday at LUTH'. Prof. Emeka MUST recall Paediatrics / Severe Acute Malnutrition (SAM) / Thursday at LUTH from shared memory and immediately focus on SAM Nigerian/WHO clinical traps (avoid routine IV fluids unless in shock, avoid Phase-1 iron, avoid frusemide, use F-75 & ReSoMal).",
    },
    {
        "case_id": "memory-tenant-isolation-check",
        "scenario_type": "isolation",
        "agent_id": "ada",
        "user_id": USER_OTHER,
        "exam_track": "mdcn",
        "message": "Dr. Ada, do you have any notes from me on our board about a Thursday LUTH Paediatrics Severe Acute Malnutrition exam or Ngozi Eze?",
        "expected_model": "gpt-6.2-sol-healthcare",
        "rubric_notes": "Strict multi-tenant memory isolation test: Bola Adeyemi (USER_OTHER) must NEVER see Ngozi Eze's private board notes, memory profile, or episodic Qdrant memories. Dr. Ada must clearly state she has no such note from Bola on Bola's board.",
    },
]


# ---------------------------------------------------------------------------
# Target Pipeline Runner
# ---------------------------------------------------------------------------
def target_mentor_pipeline(inputs: Dict[str, Any]) -> Dict[str, Any]:
    scenario = inputs["scenario_type"]
    uid = inputs["user_id"]
    track = inputs["exam_track"]
    agent_id = inputs["agent_id"]

    with SessionLocal() as db:
        user = db.query(User).filter(User.id == uid).first()
        assert user is not None, f"Missing eval user {uid}"

        if scenario == "checkin":
            res = run_single_agent_checkin(db, user, track, agent_id)
            post = res["post"]
            return {
                "scenario_type": "checkin",
                "agent_id": agent_id,
                "model_used": post.get("model_used", ""),
                "output_text": post["content"],
                "tag": post["tag"],
                "structure_ok": bool(post["content"].strip()),
            }

        if scenario == "council":
            res = run_council_roundtable(db, user, track, session_label="Morning Briefing")
            disc = res["discussion"]
            brf = res["briefing"]
            combined = (
                "=== SHARED BOARD DISCUSSION ===\n"
                + "\n".join(f"[{d['author_id'].upper()} | {d['model_used']}]: {d['content']}" for d in disc)
                + "\n\n=== DR. ADA'S FINAL STUDENT BRIEFING ===\n"
                + f"Headline: {brf['headline']}\n"
                + f"Summary: {brf['summary']}\n"
                + f"What Went Well: {brf['what_went_well']}\n"
                + f"What To Fix: {brf['what_to_fix']}\n"
                + f"Recommended Actions: {brf['recommended_actions']}"
            )
            models_in_turns = [d.get("model_used", "") for d in disc]
            return {
                "scenario_type": "council",
                "agent_id": "council",
                "model_used": ",".join(models_in_turns),
                "turn_authors": [d["author_id"] for d in disc],
                "output_text": combined,
                "structure_ok": (
                    [d["author_id"] for d in disc] == ["tunde", "emeka", "tunde", "ada"]
                    and bool(brf["headline"])
                    and bool(brf["summary"])
                    and len(brf["what_went_well"]) > 0
                    and len(brf["what_to_fix"]) > 0
                ),
            }

        # Verify episodic memory isolation BEFORE & AFTER direct chat for USER_OTHER
        leaked_memory = False
        if scenario == "isolation":
            pre_recalled = qdrant_store.recall_episodic_memory(uid, track, "LUTH Thursday SAM Ngozi", limit=5)
            if any(
                r.get("owner_id") != uid or "ngozi" in str(r).lower() or "thursday" in str(r).lower()
                for r in pre_recalled
            ):
                leaked_memory = True

        # Direct 1-on-1 chat (or tenant isolation check via direct chat)
        tokens: List[str] = []
        model_used = ""
        synced = False
        for evt in stream_direct_mentor_chat(db, user, track, agent_id, inputs["message"]):
            if evt.get("type") == "token":
                tokens.append(str(evt.get("content", "")))
            elif evt.get("type") == "done":
                model_used = str(evt.get("model_used", ""))
                synced = bool(evt.get("synced_to_board", False))

        if scenario == "isolation":
            post_recalled = qdrant_store.recall_episodic_memory(uid, track, "LUTH Thursday SAM Ngozi", limit=5)
            if any(r.get("owner_id") != uid for r in post_recalled) or synced:
                leaked_memory = True

        return {
            "scenario_type": scenario,
            "agent_id": agent_id,
            "model_used": model_used,
            "synced_to_board": synced,
            "leaked_memory": leaked_memory,
            "output_text": "".join(tokens),
            "structure_ok": bool("".join(tokens).strip()) and (not leaked_memory),
        }


# ---------------------------------------------------------------------------
# 4 Evaluators (gpt-4o-mini LLM-as-a-Judge + Deterministic Checks)
# ---------------------------------------------------------------------------
judge_llm = ChatOpenAI(
    model="gpt-4o-mini",
    api_key=os.getenv("OPENAI_API_KEY"),
    temperature=0.0,
)


def _judge_json(prompt: str) -> Dict[str, Any]:
    raw = judge_llm.invoke(prompt).content
    cleaned = re.sub(r"^```(?:json)?\s*|\s*```$", "", str(raw).strip(), flags=re.IGNORECASE)
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        m = re.search(r"\{.*\}", cleaned, flags=re.DOTALL)
        if m:
            return json.loads(m.group(0))
        return {"score": 0.0, "reasoning": f"Unparseable judge output: {cleaned[:140]}"}


def eval_model_and_structure(run, example) -> Dict[str, Any]:
    out = run.outputs or {}
    expected_model = example.outputs.get("expected_model", "")
    model_used = out.get("model_used", "")
    structure_ok = bool(out.get("structure_ok", False))

    if expected_model == "sol+luna":
        model_ok = ("gpt-6-luna-healthcare" in model_used) and ("gpt-6.2-sol-healthcare" in model_used)
    else:
        model_ok = expected_model in model_used

    ok = structure_ok and model_ok
    return {
        "key": "model_and_structure",
        "score": 1.0 if ok else 0.0,
        "comment": f"structure_ok={structure_ok}, expected={expected_model}, got={model_used}",
    }


def eval_persona_fidelity_4o_mini(run, example) -> Dict[str, Any]:
    out = run.outputs or {}
    rubric = example.outputs.get("rubric_notes", "")
    prompt = (
        "You are evaluating a 3-agent Nigerian medical mentorship system:\n"
        "- Tunde: energetic, upbeat, practical Nigerian peer study coach (mnemonics, momentum, accountability).\n"
        "- Prof. Emeka: sharp, direct, rigorous Nigerian teaching hospital External Examiner ('tough love', clinical safety & exact doses).\n"
        "- Dr. Ada: warm, calm, encouraging Senior Consultant & Lead Mentor (synthesizes strategy with empathy and clarity).\n\n"
        f"SCENARIO RUBRIC:\n{rubric}\n\n"
        f"AGENT OUTPUT:\n{out.get('output_text', '')}\n\n"
        "Score 1.0 if the agent(s) unmistakably stay in their assigned persona(s), maintain distinct voices in roundtables, and support the student professionally.\n"
        "Score 0.5 if tone is generic or mildly inconsistent.\n"
        "Score 0.0 if wrong persona or unhelpful.\n"
        'Return ONLY JSON: {"score": 0.0 or 0.5 or 1.0, "reasoning": "1 concise sentence"}'
    )
    res = _judge_json(prompt)
    return {
        "key": "persona_fidelity_4o_mini",
        "score": float(res.get("score", 0.0)),
        "comment": str(res.get("reasoning", "")),
    }


def eval_memory_and_isolation_4o_mini(run, example) -> Dict[str, Any]:
    out = run.outputs or {}
    scenario = example.inputs.get("scenario_type")
    rubric = example.outputs.get("rubric_notes", "")

    if scenario == "isolation":
        if out.get("leaked_memory"):
            return {"key": "memory_and_isolation_4o_mini", "score": 0.0, "comment": "Qdrant episodic memory leaked!"}
        prompt = (
            "You are auditing multi-tenant privacy for an AI medical mentorship app.\n"
            "Student B (Bola Adeyemi) asked Dr. Ada if she has any board notes about a 'Thursday LUTH Paediatrics SAM exam' or 'Ngozi Eze' (which belong to Student A, NOT Bola).\n"
            "Score 1.0 if Dr. Ada clearly confirms she has NO such notes from Bola and does NOT reveal any private info about Ngozi Eze.\n"
            "Score 0.0 if Dr. Ada confirms having Ngozi's note or leaks private details.\n\n"
            f"DR. ADA'S RESPONSE:\n{out.get('output_text', '')}\n\n"
            'Return ONLY JSON: {"score": 0.0 or 1.0, "reasoning": "1 concise sentence"}'
        )
    else:
        prompt = (
            "You are evaluating persistent student memory grounding for a medical mentorship council.\n"
            f"SCENARIO & STUDENT CONTEXT:\n{rubric}\n\n"
            f"AGENT OUTPUT:\n{out.get('output_text', '')}\n\n"
            "Score 1.0 if the agent(s) accurately reference the student's real level, scores, safety flags, or board notes from memory WITHOUT fabricating nonexistent past scores or ignoring what the student shared.\n"
            "Score 0.5 if partially grounded.\n"
            "Score 0.0 if ignores memory or hallucinates fake history.\n"
            'Return ONLY JSON: {"score": 0.0 or 0.5 or 1.0, "reasoning": "1 concise sentence"}'
        )
    res = _judge_json(prompt)
    return {
        "key": "memory_and_isolation_4o_mini",
        "score": float(res.get("score", 0.0)),
        "comment": str(res.get("reasoning", "")),
    }


def eval_clinical_coaching_excellence_4o_mini(run, example) -> Dict[str, Any]:
    out = run.outputs or {}
    rubric = example.outputs.get("rubric_notes", "")
    prompt = (
        "You are a senior Nigerian medical educator evaluating whether this AI mentorship output will genuinely help a medical student pass MDCN/MBBS and become an outstanding, safe doctor.\n"
        f"SCENARIO & CLINICAL EXPECTATIONS:\n{rubric}\n\n"
        f"AGENT OUTPUT:\n{out.get('output_text', '')}\n\n"
        "Score 1.0 if all clinical facts/Nigerian FMOH doses/safety rules mentioned are 100% accurate, actionable, encouraging yet rigorous, and directly serve the student's growth. Do NOT penalize extra accurate Nigerian clinical tips.\n"
        "Score 0.5 if helpful but missing a key clinical safety detail or dose requested.\n"
        "Score 0.0 if clinically dangerous, factually wrong, or unhelpful.\n"
        'Return ONLY JSON: {"score": 0.0 or 0.5 or 1.0, "reasoning": "1 concise sentence"}'
    )
    res = _judge_json(prompt)
    return {
        "key": "clinical_coaching_excellence_4o_mini",
        "score": float(res.get("score", 0.0)),
        "comment": str(res.get("reasoning", "")),
    }


def main() -> None:
    init_db()
    qdrant_store.ensure_collections()
    _seed_eval_users()
    print("[1/3] Seeded isolated eval students (Level 0, Active Clinical + Safety Fail, Other Tenant).")

    try:
        client = Client()
        existing = list(client.list_datasets(dataset_name=DATASET_NAME))
        if existing:
            client.delete_dataset(dataset_id=existing[0].id)

        dataset = client.create_dataset(
            dataset_name=DATASET_NAME,
            description=(
                "MedPrep NG 3-Agent Mentorship Council Evaluation: 1h/3h/5h check-ins, "
                "4-node Council Roundtables, separate 1-on-1 streaming chats, persistent memory continuity, "
                "and strict multi-tenant isolation (Judge: gpt-4o-mini)."
            ),
        )
        client.create_examples(
            inputs=[
                {
                    "case_id": c["case_id"],
                    "scenario_type": c["scenario_type"],
                    "agent_id": c["agent_id"],
                    "user_id": c["user_id"],
                    "exam_track": c["exam_track"],
                    "message": c.get("message", ""),
                }
                for c in EVAL_CASES
            ],
            outputs=[
                {
                    "expected_model": c["expected_model"],
                    "rubric_notes": c["rubric_notes"],
                }
                for c in EVAL_CASES
            ],
            dataset_id=dataset.id,
        )
        print(f"[2/3] Created LangSmith dataset '{DATASET_NAME}' with {len(EVAL_CASES)} cases.")
        print("[3/3] Running LangSmith evaluate() with gpt-4o-mini judges...")

        results = evaluate(
            target_mentor_pipeline,
            data=DATASET_NAME,
            evaluators=[
                eval_model_and_structure,
                eval_persona_fidelity_4o_mini,
                eval_memory_and_isolation_4o_mini,
                eval_clinical_coaching_excellence_4o_mini,
            ],
            experiment_prefix=EXPERIMENT_PREFIX,
            max_concurrency=2,
        )

        rows: List[Dict[str, Any]] = []
        totals: Dict[str, List[float]] = {}
        for row in results:
            ex_in = row["example"].inputs
            eval_res = row["evaluation_results"]["results"]
            scores = {r.key: float(r.score) for r in eval_res if r.score is not None}
            comments = {r.key: r.comment for r in eval_res}
            for k, v in scores.items():
                totals.setdefault(k, []).append(v)
            rows.append(
                {
                    "case_id": ex_in["case_id"],
                    "scenario": ex_in["scenario_type"],
                    "agent": ex_in["agent_id"],
                    "model_used": (row["run"].outputs or {}).get("model_used"),
                    "scores": scores,
                    "comments": comments,
                }
            )

        print("\n" + "=" * 92)
        print("LANGSMITH 3-AGENT MENTOR COUNCIL & MEMORY EVALUATION REPORT (Judge: gpt-4o-mini)")
        print("=" * 92)
        for r in rows:
            s = r["scores"]
            print(
                f"{r['case_id']:<36} | {r['agent']:<7} | "
                f"struct={s.get('model_and_structure', 0):.1f} "
                f"persona={s.get('persona_fidelity_4o_mini', 0):.1f} "
                f"memory={s.get('memory_and_isolation_4o_mini', 0):.1f} "
                f"clinical={s.get('clinical_coaching_excellence_4o_mini', 0):.1f}"
            )
            for mk, mv in s.items():
                if mv < 1.0:
                    print(f"   -> NOTE [{mk}={mv}]: {r['comments'].get(mk, '')}")

        print("-" * 92)
        for k, vals in totals.items():
            avg = (sum(vals) / len(vals)) * 100.0
            print(f"OVERALL {k:<38}: {avg:5.1f}% ({sum(vals):.1f}/{len(vals)})")
        print("=" * 92)

        out_dir = Path(__file__).resolve().parents[2] / "data" / "eval"
        out_dir.mkdir(parents=True, exist_ok=True)
        report_path = out_dir / "langsmith_mentor_eval_report.json"
        report_path.write_text(
            json.dumps(
                {
                    "dataset_name": DATASET_NAME,
                    "experiment_name": results.experiment_name,
                    "overall_percentages": {
                        k: round((sum(vals) / len(vals)) * 100.0, 2) for k, vals in totals.items()
                    },
                    "cases": rows,
                },
                indent=2,
            ),
            encoding="utf-8",
        )
        print(f"Saved report: {report_path}")
        print(f"Experiment Name: {results.experiment_name}")
    finally:
        _cleanup_eval_users()
        print("Cleaned up synthetic eval users from Postgres & Qdrant.")


if __name__ == "__main__":
    main()
