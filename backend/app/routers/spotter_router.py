from concurrent.futures import ThreadPoolExecutor
import random
import uuid
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.auth import get_current_user
from app.db import ExamAttempt, User, get_db
from app.services.grading import grade_spotter_answer
from app.services.qdrant_store import COLLECTION_SPOTTERS, qdrant_store
from app.taxonomy import get_track

router = APIRouter(prefix="/api/spotters", tags=["spotters"])

DIFFICULTY_LABELS = {
    "foundation": "Level 1 • Foundation",
    "clinical": "Level 2 • Clinical Core",
    "hard": "Level 3 • Exam Mastery",
}


class SpotterGradeRequest(BaseModel):
    spotter_id: str
    exam_track: str = "mdcn"
    student_answer: str


class SpotterCircuitSubmitRequest(BaseModel):
    exam_track: str = "mdcn"
    duration_seconds: int = 0
    answers: Dict[str, str]  # spotter_id -> candidate written answer


def _serialize_spotter(s: Dict[str, Any]) -> Dict[str, Any]:
    diff = (s.get("difficulty") or "clinical").lower()
    return {
        "id": s.get("id") or s.get("item_id"),
        "title": s.get("title"),
        "subject": s.get("subject"),
        "modality": s.get("modality"),
        "difficulty": diff,
        "difficulty_label": DIFFICULTY_LABELS.get(diff, "Level 2 • Clinical Core"),
        "exam_tracks": s.get("exam_tracks", []),
        "sub_tracks": s.get("sub_tracks", []),
        "image_url": s.get("image_url"),
        "clinical_stem": s.get("clinical_stem"),
        "prompts": s.get("prompts", []),
        "time_limit_sec": s.get("time_limit_sec", 60),
    }


@router.get("/stats")
def spotter_stats(
    exam_track: str = Query("mdcn"),
):
    items = qdrant_store.scroll_items(
        collection_name=COLLECTION_SPOTTERS,
        exam_track=exam_track,
        limit=100,
    )
    by_modality: Dict[str, int] = {}
    by_subject: Dict[str, int] = {}
    by_difficulty: Dict[str, int] = {"foundation": 0, "clinical": 0, "hard": 0}
    for s in items:
        mod = s.get("modality") or "clinical"
        subj = s.get("subject") or "General"
        diff = (s.get("difficulty") or "clinical").lower()
        by_modality[mod] = by_modality.get(mod, 0) + 1
        by_subject[subj] = by_subject.get(subj, 0) + 1
        if diff in by_difficulty:
            by_difficulty[diff] += 1

    return {
        "exam_track": exam_track,
        "total_available": len(items),
        "by_modality": by_modality,
        "by_subject": by_subject,
        "by_difficulty": by_difficulty,
    }


@router.get("/items")
def list_spotters(
    exam_track: str = Query("mdcn"),
    modality: Optional[str] = Query(None),
    subject: Optional[str] = Query(None),
    difficulty: Optional[str] = Query(None),
    shuffle: bool = Query(False),
    limit: int = Query(50, ge=1, le=60),
):
    items = qdrant_store.scroll_items(
        collection_name=COLLECTION_SPOTTERS,
        exam_track=exam_track,
        subject=subject if (subject and subject != "all") else None,
        extra_match={"modality": modality} if (modality and modality != "all") else None,
        limit=100,
    )
    if difficulty and difficulty.lower() != "all":
        diff_target = difficulty.lower()
        items = [s for s in items if (s.get("difficulty") or "clinical").lower() == diff_target]

    # Sort deterministically by modality & id unless shuffle requested (Timed Exam Circuit)
    if shuffle:
        random.shuffle(items)
    else:
        items.sort(key=lambda x: (str(x.get("modality", "")), str(x.get("id", ""))))

    selected = items[:limit]
    return {
        "total_available": len(items),
        "spotters": [_serialize_spotter(s) for s in selected],
    }


@router.post("/grade")
def grade_spotter(
    req: SpotterGradeRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    spotter = qdrant_store.get_by_item_id(COLLECTION_SPOTTERS, req.spotter_id)
    if not spotter:
        raise HTTPException(status_code=404, detail="Spotter item not found")

    result = grade_spotter_answer(spotter=spotter, student_answer=req.student_answer)

    # Retrieve related spotters via Qdrant hybrid similarity
    related_raw = qdrant_store.hybrid_search(
        collection_name=COLLECTION_SPOTTERS,
        query_text=f"{spotter.get('subject')} {spotter.get('title')} {spotter.get('answer')}",
        limit=4,
        exam_track=req.exam_track,
    )
    related = [
        {"id": r.get("id") or r.get("item_id"), "title": r.get("title"), "modality": r.get("modality")}
        for r in related_raw
        if (r.get("id") or r.get("item_id")) != req.spotter_id
    ][:3]
    result["related_spotters"] = related

    attempt = ExamAttempt(
        id=f"sp-{uuid.uuid4().hex[:12]}",
        user_id=user.id,
        exam_track=req.exam_track,
        mode="spotter",
        total_questions=1,
        correct_count=1 if result["is_correct"] else 0,
        score_percent=result["score_percent"],
        passed=result["is_correct"],
        subject_breakdown={spotter.get("subject", "Spotter"): result["score_percent"]},
        details=[result],
    )
    db.add(attempt)
    db.commit()
    return result


@router.post("/submit-circuit")
def submit_spotter_circuit(
    req: SpotterCircuitSubmitRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if not req.answers:
        raise HTTPException(status_code=400, detail="Submit at least one station answer.")

    pairs: List[tuple[Dict[str, Any], str]] = []
    for sid, ans in req.answers.items():
        sp = qdrant_store.get_by_item_id(COLLECTION_SPOTTERS, sid)
        if sp:
            pairs.append((sp, ans or ""))

    if not pairs:
        raise HTTPException(status_code=404, detail="No valid spotter stations found.")

    def _grade_one(item: tuple[Dict[str, Any], str]) -> Dict[str, Any]:
        sp, ans = item
        if not ans.strip():
            return {
                "spotter_id": sp.get("id") or sp.get("item_id"),
                "title": sp.get("title", ""),
                "subject": sp.get("subject", "Clinical"),
                "modality": sp.get("modality", "clinical"),
                "image_url": sp.get("image_url", ""),
                "student_answer": "",
                "is_correct": False,
                "score_percent": 0.0,
                "matched_keywords": [],
                "missed_concepts": ["No response submitted"],
                "examiner_feedback": "Station left unanswered — review the key visual findings and model answer below.",
                "critical_safety_warning": "",
                "expected_answer": sp.get("answer"),
                "key_findings": sp.get("key_findings", []),
                "management_or_significance": sp.get("management_or_significance", ""),
                "nigeria_exam_trap": sp.get("nigeria_exam_trap", ""),
                "differentials": sp.get("differentials", []),
            }
        graded = grade_spotter_answer(spotter=sp, student_answer=ans)
        graded["image_url"] = sp.get("image_url", "")
        graded["student_answer"] = ans
        return graded

    with ThreadPoolExecutor(max_workers=min(5, len(pairs))) as pool:
        details = list(pool.map(_grade_one, pairs))

    total = len(details)
    passed_count = sum(1 for d in details if d["is_correct"])
    avg_score = round(sum(float(d["score_percent"]) for d in details) / max(total, 1), 1)
    track = get_track(req.exam_track)
    pass_mark = float(track.get("pass_mark", 50))
    passed = avg_score >= pass_mark

    subj_scores: Dict[str, List[float]] = {}
    for d in details:
        subj_scores.setdefault(d.get("subject", "Clinical"), []).append(float(d["score_percent"]))
    subject_breakdown = {k: round(sum(v) / len(v), 1) for k, v in subj_scores.items()}

    attempt = ExamAttempt(
        id=f"spc-{uuid.uuid4().hex[:12]}",
        user_id=user.id,
        exam_track=req.exam_track,
        mode="spotter",
        total_questions=total,
        correct_count=passed_count,
        score_percent=avg_score,
        passed=passed,
        duration_seconds=req.duration_seconds,
        subject_breakdown=subject_breakdown,
        details=details,
    )
    db.add(attempt)
    db.commit()

    return {
        "attempt_id": attempt.id,
        "exam_track": req.exam_track,
        "total_stations": total,
        "passed_stations": passed_count,
        "score_percent": avg_score,
        "pass_mark": pass_mark,
        "passed": passed,
        "duration_seconds": req.duration_seconds,
        "gate_message": (
            f"PASSED Picture Test Circuit ({avg_score}% ≥ {int(pass_mark)}%) — Strong visual diagnostic readiness!"
            if passed
            else f"BELOW PASS MARK ({avg_score}% < {int(pass_mark)}%) — Review missed visual signs and critical traps below."
        ),
        "subject_breakdown": subject_breakdown,
        "details": details,
    }
