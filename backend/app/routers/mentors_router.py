import json
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.auth import get_current_user
from app.db import (
    CouncilBriefing,
    MentorBoardPost,
    MentorDirectMessage,
    User,
    get_db,
)
from app.graphs.mentor_council_graph import (
    MENTOR_PERSONAS,
    get_model_for_agent,
    get_or_create_memory_profile,
    get_or_create_schedule_config,
    post_student_note_to_board,
    run_council_roundtable,
    run_single_agent_checkin,
    stream_direct_mentor_chat,
)

router = APIRouter(prefix="/api/mentors", tags=["mentors"])


class TriggerRequest(BaseModel):
    exam_track: str = "mdcn"
    session_label: Optional[str] = None


class BoardNoteRequest(BaseModel):
    exam_track: str = "mdcn"
    content: str


class DirectChatRequest(BaseModel):
    exam_track: str = "mdcn"
    message: str


class ScheduleUpdateRequest(BaseModel):
    auto_enabled: Optional[bool] = None
    tunde_interval_hours: Optional[int] = None
    emeka_interval_hours: Optional[int] = None
    ada_interval_hours: Optional[int] = None
    morning_time: Optional[str] = None
    evening_time: Optional[str] = None


@router.get("/overview")
def get_mentors_overview(
    exam_track: str = Query("mdcn"),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = get_or_create_memory_profile(db, user.id, exam_track)
    cfg = get_or_create_schedule_config(db, user.id)

    briefings = (
        db.query(CouncilBriefing)
        .filter(CouncilBriefing.user_id == user.id, CouncilBriefing.exam_track == exam_track)
        .order_by(CouncilBriefing.created_at.desc())
        .limit(10)
        .all()
    )
    board_posts = (
        db.query(MentorBoardPost)
        .filter(MentorBoardPost.user_id == user.id, MentorBoardPost.exam_track == exam_track)
        .order_by(MentorBoardPost.created_at.desc())
        .limit(40)
        .all()
    )

    last_by_agent = {}
    for p in board_posts:
        if p.author_id in MENTOR_PERSONAS and p.author_id not in last_by_agent:
            last_by_agent[p.author_id] = p

    mentors_list = []
    for aid in ("ada", "emeka", "tunde"):
        meta = MENTOR_PERSONAS[aid]
        last_post = last_by_agent.get(aid)
        last_run_at = (
            cfg.last_ada_at if aid == "ada" else (cfg.last_emeka_at if aid == "emeka" else cfg.last_tunde_at)
        )
        interval = (
            cfg.ada_interval_hours if aid == "ada" else (cfg.emeka_interval_hours if aid == "emeka" else cfg.tunde_interval_hours)
        )
        mentors_list.append(
            {
                "id": aid,
                "name": meta["name"],
                "title": meta["title"],
                "role_badge": meta["role_badge"],
                "short_bio": meta["short_bio"],
                "accent": meta["accent"],
                "tier": meta["tier"],
                "model_name": get_model_for_agent(aid),
                "interval_hours": interval,
                "cadence_label": f"Every {interval}h" + (" + 2× Daily Council" if aid == "ada" else ""),
                "last_checkin_at": last_run_at.isoformat() if last_run_at else None,
                "latest_note": last_post.content if last_post else None,
                "chat_starters": meta["chat_starters"],
            }
        )

    unread_count = sum(1 for b in briefings if not b.is_read)

    return {
        "exam_track": exam_track,
        "mentors": mentors_list,
        "memory_profile": {
            "strengths": profile.strengths or [],
            "weaknesses_and_traps": profile.weaknesses_and_traps or [],
            "pinned_goals": profile.pinned_goals or [],
            "recent_wins": profile.recent_wins or [],
            "student_notes": profile.student_notes or [],
            "momentum_state": profile.momentum_state or "fresh_starter",
            "updated_at": profile.updated_at.isoformat() if profile.updated_at else None,
        },
        "unread_briefings": unread_count,
        "briefings": [
            {
                "id": b.id,
                "thread_id": b.thread_id,
                "session_label": b.session_label,
                "headline": b.headline,
                "summary": b.summary,
                "what_went_well": b.what_went_well or [],
                "what_to_fix": b.what_to_fix or [],
                "recommended_actions": b.recommended_actions or [],
                "is_read": b.is_read,
                "created_at": b.created_at.isoformat() if b.created_at else None,
            }
            for b in briefings
        ],
        "board_posts": [
            {
                "id": p.id,
                "thread_id": p.thread_id,
                "author_id": p.author_id,
                "post_type": p.post_type,
                "tag": p.tag,
                "content": p.content,
                "created_at": p.created_at.isoformat() if p.created_at else None,
            }
            for p in board_posts
        ],
        "schedule": {
            "auto_enabled": cfg.auto_enabled,
            "tunde_interval_hours": cfg.tunde_interval_hours,
            "emeka_interval_hours": cfg.emeka_interval_hours,
            "ada_interval_hours": cfg.ada_interval_hours,
            "morning_time": cfg.morning_time,
            "evening_time": cfg.evening_time,
            "last_council_at": cfg.last_council_at.isoformat() if cfg.last_council_at else None,
        },
    }


@router.post("/checkin/{agent_id}")
def trigger_agent_checkin(
    agent_id: str,
    req: TriggerRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if agent_id not in MENTOR_PERSONAS:
        raise HTTPException(status_code=404, detail="Mentor not found")
    return run_single_agent_checkin(db=db, user=user, exam_track=req.exam_track, agent_id=agent_id)


@router.post("/council/run")
def trigger_council(
    req: TriggerRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return run_council_roundtable(
        db=db,
        user=user,
        exam_track=req.exam_track,
        session_label=req.session_label or "Mentor Council Briefing",
    )


@router.post("/board/note")
def add_student_board_note(
    req: BoardNoteRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if not req.content.strip():
        raise HTTPException(status_code=400, detail="Note cannot be empty")
    return post_student_note_to_board(db=db, user=user, exam_track=req.exam_track, note_text=req.content)


@router.post("/briefings/{briefing_id}/read")
def mark_briefing_read(
    briefing_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    b = (
        db.query(CouncilBriefing)
        .filter(CouncilBriefing.id == briefing_id, CouncilBriefing.user_id == user.id)
        .first()
    )
    if not b:
        raise HTTPException(status_code=404, detail="Briefing not found")
    b.is_read = True
    db.add(b)
    db.commit()
    return {"id": b.id, "is_read": True}


@router.patch("/schedule")
def update_mentor_schedule(
    req: ScheduleUpdateRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    cfg = get_or_create_schedule_config(db, user.id)
    if req.auto_enabled is not None:
        cfg.auto_enabled = req.auto_enabled
    if req.tunde_interval_hours is not None:
        cfg.tunde_interval_hours = max(1, min(12, int(req.tunde_interval_hours)))
    if req.emeka_interval_hours is not None:
        cfg.emeka_interval_hours = max(1, min(12, int(req.emeka_interval_hours)))
    if req.ada_interval_hours is not None:
        cfg.ada_interval_hours = max(1, min(24, int(req.ada_interval_hours)))
    if req.morning_time:
        cfg.morning_time = req.morning_time.strip()[:5]
    if req.evening_time:
        cfg.evening_time = req.evening_time.strip()[:5]
    db.add(cfg)
    db.commit()
    db.refresh(cfg)
    return {
        "auto_enabled": cfg.auto_enabled,
        "tunde_interval_hours": cfg.tunde_interval_hours,
        "emeka_interval_hours": cfg.emeka_interval_hours,
        "ada_interval_hours": cfg.ada_interval_hours,
        "morning_time": cfg.morning_time,
        "evening_time": cfg.evening_time,
    }


@router.get("/chat/{agent_id}")
def get_direct_mentor_chat(
    agent_id: str,
    exam_track: str = Query("mdcn"),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if agent_id not in MENTOR_PERSONAS:
        raise HTTPException(status_code=404, detail="Mentor not found")
    msgs = (
        db.query(MentorDirectMessage)
        .filter(
            MentorDirectMessage.user_id == user.id,
            MentorDirectMessage.exam_track == exam_track,
            MentorDirectMessage.agent_id == agent_id,
        )
        .order_by(MentorDirectMessage.created_at.asc())
        .all()
    )
    return {
        "agent_id": agent_id,
        "messages": [
            {
                "id": m.id,
                "role": m.role,
                "content": m.content,
                "synced_to_board": m.synced_to_board,
                "created_at": m.created_at.isoformat() if m.created_at else None,
            }
            for m in msgs
        ],
    }


@router.delete("/chat/{agent_id}")
def clear_direct_mentor_chat(
    agent_id: str,
    exam_track: str = Query("mdcn"),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if agent_id not in MENTOR_PERSONAS:
        raise HTTPException(status_code=404, detail="Mentor not found")
    db.query(MentorDirectMessage).filter(
        MentorDirectMessage.user_id == user.id,
        MentorDirectMessage.exam_track == exam_track,
        MentorDirectMessage.agent_id == agent_id,
    ).delete()
    db.commit()
    return {"cleared": True, "agent_id": agent_id}


@router.post("/chat/{agent_id}/stream")
def stream_direct_chat(
    agent_id: str,
    req: DirectChatRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if agent_id not in MENTOR_PERSONAS:
        raise HTTPException(status_code=404, detail="Mentor not found")
    if not req.message.strip():
        raise HTTPException(status_code=400, detail="Message cannot be empty")

    def event_gen():
        for evt in stream_direct_mentor_chat(
            db=db,
            user=user,
            exam_track=req.exam_track,
            agent_id=agent_id,
            message=req.message.strip(),
        ):
            yield f"data: {json.dumps(evt)}\n\n"

    return StreamingResponse(
        event_gen(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )
