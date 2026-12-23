import uuid
from typing import Dict, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.auth import get_current_user
from app.db import ExamAttempt, User, get_db
from app.services.grading import grade_meq_submission
from app.services.qdrant_store import COLLECTION_QUESTIONS, qdrant_store

router = APIRouter(prefix="/api/meq", tags=["meq"])


class MeqGradeRequest(BaseModel):
    case_id: str
    exam_track: str = "mbbs"
    sub_track: Optional[str] = None
    answers: Dict[str, str]  # part_id -> text answer


@router.get("/cases")
def list_meq_cases(
    exam_track: str = Query("mbbs"),
    sub_track: Optional[str] = Query(None),
    subject: Optional[str] = Query(None),
):
    items = qdrant_store.scroll_items(
        collection_name=COLLECTION_QUESTIONS,
        exam_track=exam_track,
        sub_track=sub_track if (sub_track and sub_track != "all") else None,
        subject=subject if (subject and subject != "all") else None,
        extra_match={"question_type": "meq"},
        limit=30,
    )
    if not items and sub_track:
        items = qdrant_store.scroll_items(
            collection_name=COLLECTION_QUESTIONS,
            exam_track=exam_track,
            extra_match={"question_type": "meq"},
            limit=30,
        )

    return {
        "cases": [
            {
                "id": c.get("id") or c.get("item_id"),
                "title": c.get("title"),
                "subject": c.get("subject"),
                "exam_tracks": c.get("exam_tracks", []),
                "sub_tracks": c.get("sub_tracks", []),
                "vignette": c.get("vignette"),
                "total_marks": sum(
                    sum(mp.get("marks", 1) for mp in p.get("marking_points", []))
                    for p in c.get("parts", [])
                ),
                "parts": [
                    {
                        "id": p["id"],
                        "prompt": p["prompt"],
                        "max_marks": sum(mp.get("marks", 1) for mp in p.get("marking_points", [])),
                    }
                    for p in c.get("parts", [])
                ],
            }
            for c in items
        ]
    }


@router.post("/grade")
def grade_meq(
    req: MeqGradeRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    case = qdrant_store.get_by_item_id(COLLECTION_QUESTIONS, req.case_id)
    if not case or case.get("question_type") != "meq":
        raise HTTPException(status_code=404, detail="MEQ / Essay case not found")

    result = grade_meq_submission(case=case, answers=req.answers, user_id=user.id)

    attempt = ExamAttempt(
        id=f"meq-{uuid.uuid4().hex[:12]}",
        user_id=user.id,
        exam_track=req.exam_track,
        sub_track=req.sub_track,
        mode="meq",
        total_questions=len(result["parts"]),
        correct_count=sum(1 for p in result["parts"] if p["score_percent"] >= 50),
        score_percent=result["score_percent"],
        passed=result["passed"],
        subject_breakdown={case.get("subject", "MBBS"): result["score_percent"]},
        details=result["parts"],
    )
    db.add(attempt)
    db.commit()
    return result
