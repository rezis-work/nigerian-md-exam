from datetime import datetime, timezone
import random
import uuid
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.auth import get_current_user
from app.db import OsceSession, User, get_db
from app.services.grading import generate_osce_reply, grade_osce_session
from app.services.qdrant_store import COLLECTION_OSCE, qdrant_store

router = APIRouter(prefix="/api/osce", tags=["osce"])

DIFFICULTY_LABELS = {
    "foundation": "Level 1 • Foundation",
    "clinical": "Level 2 • Clinical Core",
    "hard": "Level 3 • Exam Mastery",
}

TYPE_ORDER = [
    "History Taking",
    "Counseling & Ethics",
    "Physical Examination",
    "Clinical Procedures",
    "Emergency & Data",
    "External Examiner Viva",
]


class StartOsceRequest(BaseModel):
    station_id: str
    exam_track: str = "mdcn"


class OsceMessageRequest(BaseModel):
    session_id: str
    message: str


class FinishOsceRequest(BaseModel):
    session_id: str


def _serialize_station(s: Dict[str, Any]) -> Dict[str, Any]:
    diff = (s.get("difficulty") or "clinical").lower()
    return {
        "id": s.get("id") or s.get("item_id"),
        "title": s.get("title"),
        "subject": s.get("subject"),
        "station_type": s.get("station_type"),
        "difficulty": diff,
        "difficulty_label": DIFFICULTY_LABELS.get(diff, "Level 2 • Clinical Core"),
        "ai_role": s.get("ai_role", "Standardized Patient"),
        "exam_tracks": s.get("exam_tracks", []),
        "sub_tracks": s.get("sub_tracks", []),
        "time_limit_sec": s.get("time_limit_sec", 300),
        "candidate_instructions": s.get("candidate_instructions"),
        "vital_signs": s.get("vital_signs", {}),
        "opening_prompt": s.get("opening_prompt", ""),
        "safety_flag_count": len(s.get("critical_safety_flags", [])),
    }


@router.get("/stats")
def osce_stats(
    exam_track: str = Query("mdcn"),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    stations = qdrant_store.scroll_items(
        collection_name=COLLECTION_OSCE,
        exam_track=exam_track,
        limit=100,
    )
    by_type: Dict[str, int] = {}
    by_subject: Dict[str, int] = {}
    by_difficulty: Dict[str, int] = {"foundation": 0, "clinical": 0, "hard": 0}
    for s in stations:
        st_type = s.get("station_type") or "History Taking"
        subj = s.get("subject") or "General"
        diff = (s.get("difficulty") or "clinical").lower()
        by_type[st_type] = by_type.get(st_type, 0) + 1
        by_subject[subj] = by_subject.get(subj, 0) + 1
        if diff in by_difficulty:
            by_difficulty[diff] += 1

    # Aggregate student's per-station completion status from completed OSCE sessions
    past = (
        db.query(OsceSession)
        .filter(
            OsceSession.user_id == user.id,
            OsceSession.exam_track == exam_track,
            OsceSession.status == "completed",
        )
        .order_by(OsceSession.completed_at.desc())
        .all()
    )
    completed_stations: Dict[str, Dict[str, Any]] = {}
    for p in past:
        cur = completed_stations.get(p.station_id)
        sc = float(p.score_percent or 0.0)
        if not cur:
            completed_stations[p.station_id] = {
                "best_score": sc,
                "passed": bool(p.passed),
                "attempts": 1,
                "last_safety_fail": bool(p.critical_safety_failed),
            }
        else:
            cur["attempts"] += 1
            cur["best_score"] = max(cur["best_score"], sc)
            cur["passed"] = cur["passed"] or bool(p.passed)

    return {
        "exam_track": exam_track,
        "total_available": len(stations),
        "by_type": by_type,
        "by_subject": by_subject,
        "by_difficulty": by_difficulty,
        "passed_station_count": sum(1 for v in completed_stations.values() if v["passed"]),
        "completed_stations": completed_stations,
    }


@router.get("/stations")
def list_osce_stations(
    exam_track: str = Query("mdcn"),
    station_type: Optional[str] = Query(None),
    subject: Optional[str] = Query(None),
    difficulty: Optional[str] = Query(None),
    circuit_size: Optional[int] = Query(None, ge=1, le=20),
):
    stations = qdrant_store.scroll_items(
        collection_name=COLLECTION_OSCE,
        exam_track=exam_track,
        subject=subject if (subject and subject != "all") else None,
        extra_match={"station_type": station_type} if (station_type and station_type != "all") else None,
        limit=100,
    )
    if difficulty and difficulty.lower() != "all":
        dt = difficulty.lower()
        stations = [s for s in stations if (s.get("difficulty") or "clinical").lower() == dt]

    # Balanced Day-2 OSCE Circuit sampling across station categories when circuit_size is requested
    if circuit_size:
        buckets: Dict[str, List[Dict[str, Any]]] = {}
        for s in stations:
            buckets.setdefault(s.get("station_type", "History Taking"), []).append(s)
        for lst in buckets.values():
            random.shuffle(lst)

        picked: List[Dict[str, Any]] = []
        type_cycle = [t for t in TYPE_ORDER if t in buckets] + [t for t in buckets if t not in TYPE_ORDER]
        while len(picked) < circuit_size and any(buckets.values()):
            for t in type_cycle:
                if buckets.get(t) and len(picked) < circuit_size:
                    picked.append(buckets[t].pop())
        stations = picked
    else:
        stations.sort(
            key=lambda x: (
                TYPE_ORDER.index(x.get("station_type", "")) if x.get("station_type") in TYPE_ORDER else 99,
                str(x.get("id", "")),
            )
        )

    return {
        "total_available": len(stations),
        "stations": [_serialize_station(s) for s in stations],
    }


@router.post("/start")
def start_osce(
    req: StartOsceRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    station = qdrant_store.get_by_item_id(COLLECTION_OSCE, req.station_id)
    if not station:
        raise HTTPException(status_code=404, detail="OSCE/Viva station not found")

    opening = station.get("opening_prompt") or "Good morning doctor. Thank you for seeing me today."
    initial_transcript = [
        {
            "sender": "ai",
            "role": station.get("ai_role", "Standardized Patient"),
            "text": opening,
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }
    ]
    sess = OsceSession(
        id=f"osce-{uuid.uuid4().hex[:12]}",
        user_id=user.id,
        station_id=req.station_id,
        exam_track=req.exam_track,
        station_title=station.get("title", "Clinical Station"),
        station_type=station.get("station_type", "History Taking"),
        subject=station.get("subject", "Clinical"),
        status="in_progress",
        transcript=initial_transcript,
    )
    db.add(sess)
    db.commit()
    db.refresh(sess)

    return {
        "session_id": sess.id,
        "station": _serialize_station(station),
        "transcript": initial_transcript,
    }


@router.post("/message")
def send_osce_message(
    req: OsceMessageRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    sess = (
        db.query(OsceSession)
        .filter(OsceSession.id == req.session_id, OsceSession.user_id == user.id)
        .first()
    )
    if not sess:
        raise HTTPException(status_code=404, detail="OSCE session not found")
    if sess.status == "completed":
        raise HTTPException(status_code=400, detail="OSCE session is already completed")

    station = qdrant_store.get_by_item_id(COLLECTION_OSCE, sess.station_id)
    if not station:
        raise HTTPException(status_code=404, detail="Station blueprint missing")

    transcript = list(sess.transcript or [])
    transcript.append(
        {
            "sender": "candidate",
            "role": "Candidate",
            "text": req.message.strip(),
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }
    )

    ai_reply = generate_osce_reply(
        station=station,
        transcript=transcript,
        candidate_message=req.message.strip(),
        user_id=user.id,
    )
    ai_msg = {
        "sender": "ai",
        "role": station.get("ai_role", "Standardized Patient"),
        "text": ai_reply,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }
    transcript.append(ai_msg)

    sess.transcript = transcript
    db.add(sess)
    db.commit()

    return {"session_id": sess.id, "reply": ai_msg, "transcript": transcript}


@router.post("/finish")
def finish_osce(
    req: FinishOsceRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    sess = (
        db.query(OsceSession)
        .filter(OsceSession.id == req.session_id, OsceSession.user_id == user.id)
        .first()
    )
    if not sess:
        raise HTTPException(status_code=404, detail="OSCE session not found")

    station = qdrant_store.get_by_item_id(COLLECTION_OSCE, sess.station_id)
    if not station:
        raise HTTPException(status_code=404, detail="Station blueprint missing")

    scorecard = grade_osce_session(station=station, transcript=list(sess.transcript or []), user_id=user.id)
    sess.status = "completed"
    sess.score_percent = scorecard["score_percent"]
    sess.passed = scorecard["passed"]
    sess.critical_safety_failed = scorecard["critical_safety_failed"]
    sess.scorecard = scorecard
    sess.completed_at = datetime.now(timezone.utc)
    db.add(sess)
    db.commit()

    return scorecard


@router.get("/sessions")
def list_osce_sessions(
    exam_track: Optional[str] = Query(None),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    q = db.query(OsceSession).filter(OsceSession.user_id == user.id)
    if exam_track:
        q = q.filter(OsceSession.exam_track == exam_track)
    sessions = q.order_by(OsceSession.created_at.desc()).limit(30).all()
    return {
        "sessions": [
            {
                "id": s.id,
                "station_id": s.station_id,
                "station_title": s.station_title,
                "station_type": s.station_type,
                "subject": s.subject,
                "exam_track": s.exam_track,
                "status": s.status,
                "score_percent": s.score_percent,
                "passed": s.passed,
                "critical_safety_failed": s.critical_safety_failed,
                "created_at": s.created_at.isoformat() if s.created_at else None,
            }
            for s in sessions
        ]
    }
