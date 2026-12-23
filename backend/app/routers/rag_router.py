from datetime import datetime, timezone
import json
import uuid
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, Depends, File, Form, HTTPException, Query, UploadFile
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.auth import get_current_user
from app.db import ChatMessage, ChatSession, SessionLocal, UploadedDocument, User, get_db
from app.services.ingestion import ingest_document_bytes
from app.services.qdrant_store import qdrant_store
from app.services.rag_engine import answer_with_rag, stream_answer_with_rag

router = APIRouter(prefix="/api/rag", tags=["rag"])


class RagQueryRequest(BaseModel):
    question: str
    exam_track: str = "mdcn"
    sub_track: Optional[str] = None
    subject: Optional[str] = None
    include_personal_notes: bool = True
    history: List[Dict[str, str]] = []
    model_tier: str = "auto"  # "auto" | "sol" | "luna"
    session_id: Optional[str] = None


def _make_session_title(question: str) -> str:
    clean = " ".join(question.strip().split())
    return clean[:68] + ("..." if len(clean) > 68 else "")


def _get_or_create_session(
    db: Session,
    user_id: str,
    exam_track: str,
    sub_track: Optional[str],
    question: str,
    session_id: Optional[str],
) -> ChatSession:
    if session_id:
        existing = (
            db.query(ChatSession)
            .filter(ChatSession.id == session_id, ChatSession.user_id == user_id)
            .first()
        )
        if existing:
            existing.updated_at = datetime.now(timezone.utc)
            db.add(existing)
            db.commit()
            return existing

    sess = ChatSession(
        id=f"chat-{uuid.uuid4().hex[:12]}",
        user_id=user_id,
        exam_track=exam_track,
        sub_track=sub_track,
        title=_make_session_title(question),
    )
    db.add(sess)
    db.commit()
    db.refresh(sess)
    return sess


@router.get("/sessions")
def list_chat_sessions(
    exam_track: Optional[str] = Query(None),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    q = db.query(ChatSession).filter(ChatSession.user_id == user.id)
    if exam_track:
        q = q.filter(ChatSession.exam_track == exam_track)
    sessions = q.order_by(ChatSession.updated_at.desc()).limit(30).all()
    out = []
    for s in sessions:
        msg_count = db.query(ChatMessage).filter(ChatMessage.session_id == s.id).count()
        out.append(
            {
                "id": s.id,
                "exam_track": s.exam_track,
                "sub_track": s.sub_track,
                "title": s.title,
                "message_count": msg_count,
                "updated_at": s.updated_at.isoformat() if s.updated_at else None,
                "created_at": s.created_at.isoformat() if s.created_at else None,
            }
        )
    return {"sessions": out}


@router.get("/sessions/{session_id}")
def get_chat_session(
    session_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    sess = (
        db.query(ChatSession)
        .filter(ChatSession.id == session_id, ChatSession.user_id == user.id)
        .first()
    )
    if not sess:
        raise HTTPException(status_code=404, detail="Chat session not found")

    msgs = (
        db.query(ChatMessage)
        .filter(ChatMessage.session_id == sess.id)
        .order_by(ChatMessage.created_at.asc())
        .all()
    )
    return {
        "session": {
            "id": sess.id,
            "exam_track": sess.exam_track,
            "sub_track": sess.sub_track,
            "title": sess.title,
            "updated_at": sess.updated_at.isoformat() if sess.updated_at else None,
        },
        "messages": [
            {
                "id": m.id,
                "role": m.role,
                "content": m.content,
                "selected_tier": m.model_tier,
                "selected_model": m.model_name,
                "citations": m.citations or [],
                "nigeria_alerts": m.nigeria_alerts or [],
                "safety_notes": m.safety_notes or [],
                "follow_ups": m.follow_ups or [],
                "created_at": m.created_at.isoformat() if m.created_at else None,
            }
            for m in msgs
        ],
    }


@router.delete("/sessions/{session_id}")
def delete_chat_session(
    session_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    sess = (
        db.query(ChatSession)
        .filter(ChatSession.id == session_id, ChatSession.user_id == user.id)
        .first()
    )
    if not sess:
        raise HTTPException(status_code=404, detail="Chat session not found")
    db.query(ChatMessage).filter(ChatMessage.session_id == sess.id).delete()
    db.delete(sess)
    db.commit()
    return {"deleted": True, "id": session_id}


@router.post("/query")
def rag_query(req: RagQueryRequest, user: User = Depends(get_current_user)):
    if not req.question.strip():
        raise HTTPException(status_code=400, detail="Question cannot be empty")
    return answer_with_rag(
        question=req.question.strip(),
        exam_track=req.exam_track,
        user_id=user.id,
        sub_track=req.sub_track,
        subject=req.subject,
        include_personal=req.include_personal_notes,
        history=req.history,
        model_tier=req.model_tier,
    )


@router.post("/stream")
def rag_stream(
    req: RagQueryRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    question = req.question.strip()
    if not question:
        raise HTTPException(status_code=400, detail="Question cannot be empty")

    sess = _get_or_create_session(
        db=db,
        user_id=user.id,
        exam_track=req.exam_track,
        sub_track=req.sub_track,
        question=question,
        session_id=req.session_id,
    )

    # Load recent server-side history if session already has messages
    prior_db_msgs = (
        db.query(ChatMessage)
        .filter(ChatMessage.session_id == sess.id)
        .order_by(ChatMessage.created_at.asc())
        .all()
    )
    history = (
        [{"role": m.role, "content": m.content} for m in prior_db_msgs[-8:]]
        if prior_db_msgs
        else req.history
    )

    # Persist the user's message immediately
    user_msg = ChatMessage(
        id=f"msg-{uuid.uuid4().hex[:12]}",
        session_id=sess.id,
        role="user",
        content=question,
    )
    db.add(user_msg)
    db.commit()

    session_id = sess.id
    session_title = sess.title

    def event_generator():
        yield f"data: {json.dumps({'type': 'session', 'session_id': session_id, 'title': session_title})}\n\n"

        collected_tokens: List[str] = []
        meta_citations: List[Dict[str, Any]] = []
        meta_alerts: List[str] = []
        meta_tier: str = "luna"
        meta_model: str = ""
        done_safety: List[str] = []
        done_followups: List[str] = []

        for evt in stream_answer_with_rag(
            question=question,
            exam_track=req.exam_track,
            user_id=user.id,
            sub_track=req.sub_track,
            subject=req.subject,
            include_personal=req.include_personal_notes,
            history=history,
            model_tier=req.model_tier,
        ):
            etype = evt.get("type")
            if etype == "meta":
                meta_citations = evt.get("citations", [])
                meta_alerts = evt.get("nigeria_guideline_alerts", [])
                meta_tier = evt.get("selected_tier", "luna")
                meta_model = evt.get("selected_model", "")
            elif etype == "token":
                collected_tokens.append(str(evt.get("content", "")))
            elif etype == "done":
                done_safety = evt.get("safety_notes", [])
                done_followups = evt.get("follow_up_suggestions", [])
                meta_tier = evt.get("selected_tier", meta_tier)
                meta_model = evt.get("selected_model", evt.get("provider", meta_model))

                # Persist completed assistant message to DB
                full_content = "".join(collected_tokens).strip()
                if full_content:
                    with SessionLocal() as save_db:
                        ai_msg = ChatMessage(
                            id=f"msg-{uuid.uuid4().hex[:12]}",
                            session_id=session_id,
                            role="assistant",
                            content=full_content,
                            model_tier=meta_tier,
                            model_name=meta_model,
                            citations=meta_citations,
                            nigeria_alerts=meta_alerts,
                            safety_notes=done_safety,
                            follow_ups=done_followups,
                        )
                        save_db.add(ai_msg)
                        s_row = save_db.query(ChatSession).filter(ChatSession.id == session_id).first()
                        if s_row:
                            s_row.updated_at = datetime.now(timezone.utc)
                            save_db.add(s_row)
                        save_db.commit()

                evt["session_id"] = session_id

            yield f"data: {json.dumps(evt)}\n\n"

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )


@router.post("/upload")
async def upload_study_note(
    file: UploadFile = File(...),
    title: str = Form(...),
    exam_tracks: str = Form("mdcn,mbbs,primaries"),
    subject: str = Form("General"),
    source_authority: str = Form("user_upload"),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    data = await file.read()
    if not data:
        raise HTTPException(status_code=400, detail="Uploaded file is empty")
    if len(data) > 15 * 1024 * 1024:
        raise HTTPException(status_code=413, detail="File exceeds 15MB upload limit")

    tracks_list: List[str] = [t.strip() for t in exam_tracks.split(",") if t.strip()]
    try:
        doc = ingest_document_bytes(
            db=db,
            owner_id=user.id,
            title=title.strip() or (file.filename or "Uploaded Note"),
            filename=file.filename or "note.txt",
            data=data,
            exam_tracks=tracks_list,
            subject=subject.strip() or "General",
            source_authority=source_authority,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    return {
        "id": doc.id,
        "title": doc.title,
        "filename": doc.filename,
        "exam_tracks": doc.exam_tracks,
        "subject": doc.subject,
        "chunk_count": doc.chunk_count,
        "owner_id": doc.owner_id,
    }


@router.get("/documents")
def list_user_documents(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    docs = (
        db.query(UploadedDocument)
        .filter(UploadedDocument.owner_id == user.id)
        .order_by(UploadedDocument.created_at.desc())
        .all()
    )
    return {
        "documents": [
            {
                "id": d.id,
                "title": d.title,
                "filename": d.filename,
                "exam_tracks": d.exam_tracks,
                "subject": d.subject,
                "source_authority": d.source_authority,
                "chunk_count": d.chunk_count,
                "created_at": d.created_at.isoformat() if d.created_at else None,
            }
            for d in docs
        ]
    }


@router.delete("/documents/{doc_id}")
def delete_user_document(doc_id: str, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    doc = (
        db.query(UploadedDocument)
        .filter(UploadedDocument.id == doc_id, UploadedDocument.owner_id == user.id)
        .first()
    )
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    qdrant_store.delete_by_doc_id(doc_id)
    db.delete(doc)
    db.commit()
    return {"deleted": True, "id": doc_id}
