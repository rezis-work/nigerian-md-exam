import random
import uuid
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.auth import get_current_user
from app.db import ExamAttempt, User, get_db
from app.graphs.cbt_generator_graph import (
    DIFFICULTY_SPECS,
    extract_student_weaknesses,
    generate_adaptive_cbt_questions,
)
from app.services.qdrant_store import COLLECTION_QUESTIONS, qdrant_store
from app.services.rag_engine import explain_mcq_with_rag
from app.taxonomy import get_track

router = APIRouter(prefix="/api/cbt", tags=["cbt"])


class CbtSubmitRequest(BaseModel):
    exam_track: str
    sub_track: Optional[str] = None
    duration_seconds: int = 0
    answers: Dict[str, int]  # question_id -> chosen_option_index


class CbtCheckSingleRequest(BaseModel):
    question_id: str
    chosen_index: int


class CbtExplainRequest(BaseModel):
    question_id: str
    chosen_index: Optional[int] = None


class CbtGenerateRequest(BaseModel):
    exam_track: str = "mdcn"
    sub_track: Optional[str] = None
    subject: Optional[str] = None
    difficulty: str = "clinical"  # "foundation" | "clinical" | "hard"
    count: int = 5
    use_weaknesses: bool = True
    include_personal_notes: bool = True


def _normalize_difficulty(raw: str) -> str:
    val = (raw or "clinical").lower()
    if val in ("easy", "foundation", "level1", "level_1"):
        return "foundation"
    if val in ("hard", "mastery", "level3", "level_3"):
        return "hard"
    return "clinical"


def _sanitize_question(q: Dict[str, Any]) -> Dict[str, Any]:
    diff = _normalize_difficulty(str(q.get("difficulty", "clinical")))
    return {
        "id": q.get("id") or q.get("item_id"),
        "exam_tracks": q.get("exam_tracks", []),
        "sub_tracks": q.get("sub_tracks", []),
        "subject": q.get("subject", "General"),
        "subtopic": q.get("subtopic", ""),
        "difficulty": diff,
        "difficulty_label": DIFFICULTY_SPECS[diff]["label"],
        "year_tag": q.get("year_tag", "High-Yield"),
        "stem": q.get("stem", ""),
        "options": q.get("options", []),
        "image_url": q.get("image_url"),
        "nigeria_guideline_note": q.get("nigeria_guideline_note", ""),
        "is_ai_generated": str(q.get("id") or q.get("item_id") or "").startswith("ai-mcq-"),
    }


def _filter_visible_to_user(items: List[Dict[str, Any]], user_id: str) -> List[Dict[str, Any]]:
    return [q for q in items if (q.get("owner_id") in (None, "", "global", user_id))]


@router.get("/stats")
def get_cbt_stats(
    exam_track: str = Query("mdcn"),
    sub_track: Optional[str] = Query(None),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    track = get_track(exam_track)
    sub_meta = next((s for s in track["sub_tracks"] if s["id"] == sub_track), track["sub_tracks"][0])
    all_items = _filter_visible_to_user(
        qdrant_store.scroll_items(
            collection_name=COLLECTION_QUESTIONS,
            exam_track=exam_track,
            extra_match={"question_type": "sba_mcq"},
            limit=300,
        ),
        user.id,
    )

    by_difficulty = {"foundation": 0, "clinical": 0, "hard": 0}
    by_subject: Dict[str, int] = {s: 0 for s in sub_meta.get("subjects", [])}
    for q in all_items:
        d = _normalize_difficulty(str(q.get("difficulty", "clinical")))
        by_difficulty[d] = by_difficulty.get(d, 0) + 1
        subj = q.get("subject", "General")
        by_subject[subj] = by_subject.get(subj, 0) + 1

    weaknesses = extract_student_weaknesses(db, user, exam_track)
    return {
        "exam_track": exam_track,
        "sub_track": sub_meta["id"],
        "total_available": len(all_items),
        "by_difficulty": by_difficulty,
        "by_subject": by_subject,
        "has_weakness_data": len(weaknesses) > 0,
        "weakness_count": len(weaknesses),
    }


@router.get("/questions")
def get_cbt_questions(
    exam_track: str = Query("mdcn"),
    sub_track: Optional[str] = Query(None),
    subject: Optional[str] = Query(None),
    difficulty: Optional[str] = Query("all"),
    mode: str = Query("practice"),  # practice | timed | adaptive | mock
    limit: int = Query(10, ge=1, le=60),
    auto_generate: bool = Query(False),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    raw_items = _filter_visible_to_user(
        qdrant_store.scroll_items(
            collection_name=COLLECTION_QUESTIONS,
            exam_track=exam_track,
            sub_track=sub_track if (sub_track and sub_track != "all") else None,
            subject=subject if (subject and subject != "all") else None,
            extra_match={"question_type": "sba_mcq"},
            limit=250,
        ),
        user.id,
    )

    # Broaden sub_track if narrow filter returned few items
    if len(raw_items) < limit and sub_track and sub_track != "all":
        broader = _filter_visible_to_user(
            qdrant_store.scroll_items(
                collection_name=COLLECTION_QUESTIONS,
                exam_track=exam_track,
                subject=subject if (subject and subject != "all") else None,
                extra_match={"question_type": "sba_mcq"},
                limit=250,
            ),
            user.id,
        )
        seen = {q.get("id") or q.get("item_id") for q in raw_items}
        for b in broader:
            bid = b.get("id") or b.get("item_id")
            if bid not in seen:
                raw_items.append(b)
                seen.add(bid)

    # Difficulty filter
    if difficulty and difficulty.lower() != "all":
        norm_req = _normalize_difficulty(difficulty)
        filtered_diff = [q for q in raw_items if _normalize_difficulty(str(q.get("difficulty", "clinical"))) == norm_req]
        if filtered_diff or auto_generate:
            raw_items = filtered_diff

    # Adaptive mode: prioritize questions in student's weakest subjects
    if mode == "adaptive":
        attempts = (
            db.query(ExamAttempt)
            .filter(ExamAttempt.user_id == user.id, ExamAttempt.exam_track == exam_track)
            .order_by(ExamAttempt.created_at.desc())
            .limit(10)
            .all()
        )
        subj_scores: Dict[str, List[float]] = {}
        for a in attempts:
            for s, sc in (a.subject_breakdown or {}).items():
                subj_scores.setdefault(s, []).append(float(sc))
        weak_order = {
            s: (sum(v) / len(v)) for s, v in subj_scores.items()
        }
        raw_items.sort(key=lambda q: weak_order.get(q.get("subject", ""), 45.0))
    else:
        random.shuffle(raw_items)

    # Auto-generate fresh Luna questions on the fly if pool has fewer items than requested!
    newly_generated = 0
    if auto_generate and len(raw_items) < limit:
        needed = min(10, limit - len(raw_items))
        gen_diff = _normalize_difficulty(difficulty) if (difficulty and difficulty != "all") else "clinical"
        gen_res = generate_adaptive_cbt_questions(
            db=db,
            user=user,
            exam_track=exam_track,
            sub_track=sub_track,
            subject=subject if (subject and subject != "all") else None,
            difficulty=gen_diff,
            count=needed,
            include_personal_notes=True,
            persist=True,
        )
        new_qs = gen_res.get("questions", [])
        newly_generated = len(new_qs)
        raw_items = new_qs + raw_items

    selected = raw_items[:limit]
    return {
        "questions": [_sanitize_question(q) for q in selected],
        "total": len(selected),
        "newly_generated": newly_generated,
        "mode": mode,
        "difficulty": difficulty,
    }


@router.post("/generate")
def generate_cbt_set(
    req: CbtGenerateRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    count = max(1, min(15, req.count))
    res = generate_adaptive_cbt_questions(
        db=db,
        user=user,
        exam_track=req.exam_track,
        sub_track=req.sub_track or user.active_sub_track,
        subject=req.subject if (req.subject and req.subject != "all") else None,
        difficulty=_normalize_difficulty(req.difficulty),
        count=count,
        focus_weaknesses=extract_student_weaknesses(db, user, req.exam_track) if req.use_weaknesses else [],
        include_personal_notes=req.include_personal_notes,
        persist=True,
    )
    return {
        "questions": [_sanitize_question(q) for q in res["questions"]],
        "generated_count": len(res["questions"]),
        "persisted_count": res["persisted_count"],
        "model_used": res["model_used"],
    }


@router.post("/check-single")
def check_single_question(
    req: CbtCheckSingleRequest,
    user: User = Depends(get_current_user),
):
    q = qdrant_store.get_by_item_id(COLLECTION_QUESTIONS, req.question_id)
    if not q:
        raise HTTPException(status_code=404, detail="Question not found")
    correct_idx = int(q.get("correct_index", 0))
    return {
        "question_id": req.question_id,
        "chosen_index": req.chosen_index,
        "correct_index": correct_idx,
        "is_correct": int(req.chosen_index) == correct_idx,
        "explanation": q.get("explanation", ""),
        "nigeria_guideline_note": q.get("nigeria_guideline_note", ""),
        "source_citation": q.get("source_citation", "Nigerian Medical Curriculum"),
    }


@router.post("/submit")
def submit_cbt(
    req: CbtSubmitRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if not req.answers:
        raise HTTPException(status_code=400, detail="No answers submitted")

    correct = 0
    total = 0
    subject_stats: Dict[str, Dict[str, int]] = {}
    details: List[Dict[str, Any]] = []

    for qid, chosen_idx in req.answers.items():
        q = qdrant_store.get_by_item_id(COLLECTION_QUESTIONS, qid)
        if not q:
            continue
        total += 1
        correct_idx = int(q.get("correct_index", 0))
        is_right = int(chosen_idx) == correct_idx
        if is_right:
            correct += 1
        subj = q.get("subject", "General")
        subject_stats.setdefault(subj, {"correct": 0, "total": 0})
        subject_stats[subj]["total"] += 1
        if is_right:
            subject_stats[subj]["correct"] += 1

        details.append(
            {
                "question_id": qid,
                "subject": subj,
                "difficulty": _normalize_difficulty(str(q.get("difficulty", "clinical"))),
                "stem": q.get("stem", ""),
                "options": q.get("options", []),
                "chosen_index": chosen_idx,
                "correct_index": correct_idx,
                "is_correct": is_right,
                "explanation": q.get("explanation", ""),
                "nigeria_guideline_note": q.get("nigeria_guideline_note", ""),
                "source_citation": q.get("source_citation", "Nigerian Medical Curriculum"),
            }
        )

    score_pct = round((correct / max(total, 1)) * 100.0, 1)
    passed = score_pct >= 50.0
    breakdown_pct = {
        s: round((v["correct"] / max(v["total"], 1)) * 100.0, 1) for s, v in subject_stats.items()
    }

    attempt = ExamAttempt(
        id=f"att-{uuid.uuid4().hex[:12]}",
        user_id=user.id,
        exam_track=req.exam_track,
        sub_track=req.sub_track,
        mode="cbt",
        total_questions=total,
        correct_count=correct,
        score_percent=score_pct,
        passed=passed,
        duration_seconds=req.duration_seconds,
        subject_breakdown=breakdown_pct,
        details=details,
    )
    db.add(attempt)
    db.commit()

    return {
        "attempt_id": attempt.id,
        "exam_track": req.exam_track,
        "total_questions": total,
        "correct_count": correct,
        "score_percent": score_pct,
        "pass_mark": 50.0,
        "passed": passed,
        "gate_message": (
            "PASSED CBT GATE (≥50%) — Eligible to advance to Clinical / OSCE Stage."
            if (req.exam_track == "mdcn" and passed)
            else (
                "BELOW 50% PASS MARK — In MDCN, failing CBT blocks entry to OSCE. Review missed items below."
                if req.exam_track == "mdcn"
                else ("PASS (≥50%)" if passed else "BELOW 50% PASS THRESHOLD — Focus on weak subjects below.")
            )
        ),
        "subject_breakdown": breakdown_pct,
        "details": details,
    }


@router.post("/explain")
def explain_cbt_question(req: CbtExplainRequest, user: User = Depends(get_current_user)):
    q = qdrant_store.get_by_item_id(COLLECTION_QUESTIONS, req.question_id)
    if not q:
        raise HTTPException(status_code=404, detail="Question not found")
    return explain_mcq_with_rag(question=q, chosen_index=req.chosen_index, user_id=user.id)
