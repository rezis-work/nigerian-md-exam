from datetime import datetime, timezone
import re
import uuid
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel
from sqlalchemy import and_, or_
from sqlalchemy.orm import Session

from app.auth import DEMO_USER_ID, get_current_user
from app.config import get_settings
from app.db import (
    CommunityMessage,
    StudentConnection,
    StudyGroup,
    StudyGroupMember,
    User,
    get_db,
)
from app.taxonomy import TRACKS

router = APIRouter(prefix="/api/community", tags=["community"])


class ConnectionRequestBody(BaseModel):
    target_user_id: str


class ConnectionRespondBody(BaseModel):
    action: str  # "accept" | "decline"


class CreateGroupBody(BaseModel):
    name: str
    description: str = ""
    exam_track: str = "mdcn"
    focus_subject: str = "All Subjects"
    is_public: bool = True
    member_ids: List[str] = []


class InviteGroupBody(BaseModel):
    user_ids: List[str]


class SendMessageBody(BaseModel):
    content: str


class JoinStudyCallBody(BaseModel):
    room_type: str  # "dm" | "group"
    target_id: str  # partner user_id (for dm) or group_id (for group)
    media_mode: str = "video"  # "video" | "audio"
    notify_chat: bool = True


class EndStudyCallBody(BaseModel):
    room_type: str
    target_id: str


def _dm_room_id(u1: str, u2: str) -> str:
    a, b = sorted([u1, u2])
    return f"dm:{a}:{b}"


def _group_room_id(group_id: str) -> str:
    return f"group:{group_id}"


def _safe_stream_id(raw: str) -> str:
    cleaned = re.sub(r"[^a-zA-Z0-9_-]", "-", raw or "study")
    return cleaned[:54] or "study"


def _public_user_card(u: User) -> Dict[str, Any]:
    return {
        "id": u.id,
        "full_name": u.full_name,
        "email": u.email,
        "active_track": u.active_track,
        "active_sub_track": u.active_sub_track,
        "school_or_country": u.school_or_country or "",
        "current_level": u.current_level or "",
        "target_specialty": u.target_specialty or "",
        "graduation_year": u.graduation_year or "",
        "avatar_color": u.avatar_color or "emerald",
        "bio": (u.bio or "")[:180],
    }


def _find_connection(db: Session, u1: str, u2: str) -> Optional[StudentConnection]:
    return (
        db.query(StudentConnection)
        .filter(
            or_(
                and_(StudentConnection.requester_id == u1, StudentConnection.addressee_id == u2),
                and_(StudentConnection.requester_id == u2, StudentConnection.addressee_id == u1),
            )
        )
        .first()
    )


def _assert_room_access(db: Session, user: User, room_type: str, target_id: str) -> Dict[str, Any]:
    if room_type == "dm":
        partner = db.query(User).filter(User.id == target_id).first()
        if not partner:
            raise HTTPException(status_code=404, detail="Student not found")
        conn = _find_connection(db, user.id, partner.id)
        if not conn or conn.status != "accepted":
            raise HTTPException(
                status_code=403,
                detail="Connect as study partners first before messaging or calling.",
            )
        return {
            "room_id": _dm_room_id(user.id, partner.id),
            "title": partner.full_name,
            "partner": partner,
        }
    if room_type == "group":
        grp = db.query(StudyGroup).filter(StudyGroup.id == target_id).first()
        if not grp:
            raise HTTPException(status_code=404, detail="Study group not found")
        mem = (
            db.query(StudyGroupMember)
            .filter(StudyGroupMember.group_id == grp.id, StudyGroupMember.user_id == user.id)
            .first()
        )
        if not mem:
            raise HTTPException(status_code=403, detail="Join this study group first to chat or call.")
        return {
            "room_id": _group_room_id(grp.id),
            "title": grp.name,
            "group": grp,
        }
    raise HTTPException(status_code=400, detail="Invalid room_type (must be 'dm' or 'group')")


def _serialize_message(m: CommunityMessage, user_map: Dict[str, User]) -> Dict[str, Any]:
    sender = user_map.get(m.sender_id)
    return {
        "id": m.id,
        "room_type": m.room_type,
        "room_id": m.room_id,
        "sender_id": m.sender_id,
        "sender_name": sender.full_name if sender else "Student",
        "sender_avatar_color": (sender.avatar_color if sender else "emerald") or "emerald",
        "sender_school": (sender.school_or_country if sender else "") or "",
        "message_type": m.message_type or "text",
        "content": m.content,
        "metadata": m.metadata_json or {},
        "created_at": m.created_at.isoformat() if m.created_at else None,
    }


@router.get("/users/search")
def search_students(
    q: str = Query("", max_length=120),
    exam_track: str = Query("all"),
    limit: int = Query(25, ge=1, le=50),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    query = db.query(User).filter(User.id != user.id, User.id != DEMO_USER_ID)
    if exam_track and exam_track != "all" and exam_track in TRACKS:
        query = query.filter(User.active_track == exam_track)

    cleaned = q.strip()
    if cleaned:
        pattern = f"%{cleaned}%"
        query = query.filter(
            or_(
                User.full_name.ilike(pattern),
                User.email.ilike(pattern),
                User.school_or_country.ilike(pattern),
                User.target_specialty.ilike(pattern),
                User.current_level.ilike(pattern),
            )
        )

    candidates = query.order_by(User.created_at.desc()).limit(limit).all()

    # Load all existing connections involving current user in one query
    conns = (
        db.query(StudentConnection)
        .filter(
            or_(
                StudentConnection.requester_id == user.id,
                StudentConnection.addressee_id == user.id,
            )
        )
        .all()
    )
    conn_by_other: Dict[str, StudentConnection] = {}
    for c in conns:
        other_id = c.addressee_id if c.requester_id == user.id else c.requester_id
        conn_by_other[other_id] = c

    results = []
    for cand in candidates:
        c = conn_by_other.get(cand.id)
        if not c or c.status == "declined":
            rel = "none"
            cid = None
        elif c.status == "accepted":
            rel = "accepted"
            cid = c.id
        elif c.requester_id == user.id:
            rel = "pending_sent"
            cid = c.id
        else:
            rel = "pending_received"
            cid = c.id

        results.append(
            {
                **_public_user_card(cand),
                "connection_status": rel,
                "connection_id": cid,
            }
        )

    return {"users": results, "total": len(results)}


@router.get("/connections")
def list_connections(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    conns = (
        db.query(StudentConnection)
        .filter(
            or_(
                StudentConnection.requester_id == user.id,
                StudentConnection.addressee_id == user.id,
            ),
            StudentConnection.status != "declined",
        )
        .order_by(StudentConnection.updated_at.desc())
        .all()
    )

    other_ids = {
        c.addressee_id if c.requester_id == user.id else c.requester_id for c in conns
    }
    users_by_id = (
        {u.id: u for u in db.query(User).filter(User.id.in_(other_ids)).all()}
        if other_ids
        else {}
    )

    friends: List[Dict[str, Any]] = []
    incoming: List[Dict[str, Any]] = []
    outgoing: List[Dict[str, Any]] = []

    for c in conns:
        other_id = c.addressee_id if c.requester_id == user.id else c.requester_id
        other = users_by_id.get(other_id)
        if not other:
            continue
        card = _public_user_card(other)
        if c.status == "accepted":
            room_id = _dm_room_id(user.id, other.id)
            last_msg = (
                db.query(CommunityMessage)
                .filter(CommunityMessage.room_id == room_id)
                .order_by(CommunityMessage.created_at.desc())
                .first()
            )
            friends.append(
                {
                    "connection_id": c.id,
                    "room_id": room_id,
                    "user": card,
                    "last_message": last_msg.content[:90] if last_msg else "",
                    "last_message_at": last_msg.created_at.isoformat() if last_msg and last_msg.created_at else None,
                    "last_message_type": last_msg.message_type if last_msg else None,
                }
            )
        elif c.addressee_id == user.id:
            incoming.append(
                {
                    "connection_id": c.id,
                    "user": card,
                    "created_at": c.created_at.isoformat() if c.created_at else None,
                }
            )
        else:
            outgoing.append(
                {
                    "connection_id": c.id,
                    "user": card,
                    "created_at": c.created_at.isoformat() if c.created_at else None,
                }
            )

    return {
        "friends": friends,
        "incoming_requests": incoming,
        "outgoing_requests": outgoing,
    }


@router.post("/connections/request")
def send_connection_request(
    req: ConnectionRequestBody,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if req.target_user_id == user.id:
        raise HTTPException(status_code=400, detail="You cannot add yourself.")
    target = db.query(User).filter(User.id == req.target_user_id).first()
    if not target:
        raise HTTPException(status_code=404, detail="Student not found.")

    existing = _find_connection(db, user.id, target.id)
    if existing:
        if existing.status == "accepted":
            return {"connection_id": existing.id, "status": "accepted", "message": "Already connected!"}
        if existing.status == "pending":
            # Mutual request -> auto-accept!
            if existing.addressee_id == user.id:
                existing.status = "accepted"
                db.add(existing)
                db.commit()
                return {
                    "connection_id": existing.id,
                    "status": "accepted",
                    "message": f"You and {target.full_name} are now study partners!",
                }
            return {"connection_id": existing.id, "status": "pending_sent", "message": "Request already sent."}
        # Previously declined -> revive as new pending request
        existing.requester_id = user.id
        existing.addressee_id = target.id
        existing.status = "pending"
        db.add(existing)
        db.commit()
        return {"connection_id": existing.id, "status": "pending_sent", "message": "Study partner request sent!"}

    conn = StudentConnection(
        id=f"conn-{uuid.uuid4().hex[:12]}",
        requester_id=user.id,
        addressee_id=target.id,
        status="pending",
    )
    db.add(conn)
    db.commit()
    return {
        "connection_id": conn.id,
        "status": "pending_sent",
        "message": f"Study partner request sent to {target.full_name}.",
    }


@router.post("/connections/{connection_id}/respond")
def respond_connection_request(
    connection_id: str,
    req: ConnectionRespondBody,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    conn = db.query(StudentConnection).filter(StudentConnection.id == connection_id).first()
    if not conn or conn.addressee_id != user.id:
        raise HTTPException(status_code=404, detail="Incoming request not found.")
    action = req.action.strip().lower()
    if action not in ("accept", "decline"):
        raise HTTPException(status_code=400, detail="Action must be 'accept' or 'decline'.")

    conn.status = "accepted" if action == "accept" else "declined"
    db.add(conn)

    if action == "accept":
        room_id = _dm_room_id(conn.requester_id, conn.addressee_id)
        welcome = CommunityMessage(
            id=f"cmsg-{uuid.uuid4().hex[:12]}",
            room_type="dm",
            room_id=room_id,
            sender_id=user.id,
            message_type="system",
            content=f"{user.full_name} accepted your study partner request. Start chatting or launch a live study call!",
        )
        db.add(welcome)

    db.commit()
    return {"connection_id": conn.id, "status": conn.status}


@router.delete("/connections/{connection_id}")
def delete_connection(
    connection_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    conn = db.query(StudentConnection).filter(StudentConnection.id == connection_id).first()
    if not conn or user.id not in (conn.requester_id, conn.addressee_id):
        raise HTTPException(status_code=404, detail="Connection not found.")
    db.delete(conn)
    db.commit()
    return {"deleted": True, "connection_id": connection_id}


def _serialize_group(
    db: Session,
    grp: StudyGroup,
    members: List[StudyGroupMember],
    users_by_id: Dict[str, User],
    current_user_id: str,
) -> Dict[str, Any]:
    room_id = _group_room_id(grp.id)
    last_msg = (
        db.query(CommunityMessage)
        .filter(CommunityMessage.room_id == room_id)
        .order_by(CommunityMessage.created_at.desc())
        .first()
    )
    is_member = any(m.user_id == current_user_id for m in members)
    my_role = next((m.role for m in members if m.user_id == current_user_id), None)
    member_previews = []
    for m in members[:8]:
        u = users_by_id.get(m.user_id)
        if u:
            member_previews.append(
                {
                    "id": u.id,
                    "full_name": u.full_name,
                    "avatar_color": u.avatar_color or "emerald",
                    "role": m.role,
                    "school_or_country": u.school_or_country or "",
                }
            )
    return {
        "id": grp.id,
        "room_id": room_id,
        "name": grp.name,
        "description": grp.description or "",
        "exam_track": grp.exam_track,
        "focus_subject": grp.focus_subject or "All Subjects",
        "is_public": bool(grp.is_public),
        "created_by": grp.created_by,
        "is_member": is_member,
        "my_role": my_role,
        "member_count": len(members),
        "members": member_previews,
        "active_call_id": grp.active_call_id,
        "active_call_started_by": grp.active_call_started_by,
        "last_message": last_msg.content[:90] if last_msg else "",
        "last_message_at": last_msg.created_at.isoformat() if last_msg and last_msg.created_at else None,
        "created_at": grp.created_at.isoformat() if grp.created_at else None,
    }


@router.get("/groups")
def list_groups(
    exam_track: str = Query("all"),
    q: str = Query("", max_length=120),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    my_memberships = db.query(StudyGroupMember).filter(StudyGroupMember.user_id == user.id).all()
    my_group_ids = {m.group_id for m in my_memberships}

    all_groups_q = db.query(StudyGroup)
    if exam_track and exam_track != "all" and exam_track in TRACKS:
        all_groups_q = all_groups_q.filter(StudyGroup.exam_track == exam_track)
    cleaned = q.strip()
    if cleaned:
        pat = f"%{cleaned}%"
        all_groups_q = all_groups_q.filter(
            or_(
                StudyGroup.name.ilike(pat),
                StudyGroup.description.ilike(pat),
                StudyGroup.focus_subject.ilike(pat),
            )
        )

    all_groups = all_groups_q.order_by(StudyGroup.created_at.desc()).limit(60).all()
    # Ensure user's own groups are always included even if filtered by track when viewing my_groups
    my_groups_raw = (
        db.query(StudyGroup).filter(StudyGroup.id.in_(my_group_ids)).order_by(StudyGroup.created_at.desc()).all()
        if my_group_ids
        else []
    )
    relevant_ids = {g.id for g in all_groups} | {g.id for g in my_groups_raw}
    all_members = (
        db.query(StudyGroupMember).filter(StudyGroupMember.group_id.in_(relevant_ids)).all()
        if relevant_ids
        else []
    )
    members_by_group: Dict[str, List[StudyGroupMember]] = {}
    user_ids = set()
    for m in all_members:
        members_by_group.setdefault(m.group_id, []).append(m)
        user_ids.add(m.user_id)

    users_by_id = (
        {u.id: u for u in db.query(User).filter(User.id.in_(user_ids)).all()}
        if user_ids
        else {}
    )

    my_groups = [
        _serialize_group(db, g, members_by_group.get(g.id, []), users_by_id, user.id)
        for g in my_groups_raw
    ]
    discover_groups = [
        _serialize_group(db, g, members_by_group.get(g.id, []), users_by_id, user.id)
        for g in all_groups
        if g.is_public and g.id not in my_group_ids
    ]
    return {"my_groups": my_groups, "discover_groups": discover_groups}


@router.post("/groups")
def create_group(
    req: CreateGroupBody,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    name = req.name.strip()
    if len(name) < 3:
        raise HTTPException(status_code=400, detail="Group name must be at least 3 characters.")
    track_id = req.exam_track if req.exam_track in TRACKS else user.active_track

    grp = StudyGroup(
        id=f"grp-{uuid.uuid4().hex[:10]}",
        name=name[:160],
        description=req.description.strip()[:500],
        exam_track=track_id,
        focus_subject=(req.focus_subject or "All Subjects").strip()[:128],
        is_public=bool(req.is_public),
        created_by=user.id,
    )
    db.add(grp)
    db.flush()

    creator_mem = StudyGroupMember(
        id=f"gm-{uuid.uuid4().hex[:12]}",
        group_id=grp.id,
        user_id=user.id,
        role="admin",
    )
    db.add(creator_mem)

    added_members = [creator_mem]
    seen_uids = {user.id}
    for uid in req.member_ids[:20]:
        if uid in seen_uids:
            continue
        target = db.query(User).filter(User.id == uid).first()
        if not target:
            continue
        seen_uids.add(uid)
        m = StudyGroupMember(
            id=f"gm-{uuid.uuid4().hex[:12]}",
            group_id=grp.id,
            user_id=uid,
            role="member",
        )
        db.add(m)
        added_members.append(m)

    welcome = CommunityMessage(
        id=f"cmsg-{uuid.uuid4().hex[:12]}",
        room_type="group",
        room_id=_group_room_id(grp.id),
        sender_id=user.id,
        message_type="system",
        content=f"{user.full_name} created study group \"{grp.name}\" ({grp.focus_subject}). Welcome everyone!",
    )
    db.add(welcome)
    db.commit()
    db.refresh(grp)

    users_by_id = {u.id: u for u in db.query(User).filter(User.id.in_(seen_uids)).all()}
    return _serialize_group(db, grp, added_members, users_by_id, user.id)


@router.post("/groups/{group_id}/join")
def join_group(
    group_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    grp = db.query(StudyGroup).filter(StudyGroup.id == group_id).first()
    if not grp:
        raise HTTPException(status_code=404, detail="Study group not found.")
    existing = (
        db.query(StudyGroupMember)
        .filter(StudyGroupMember.group_id == grp.id, StudyGroupMember.user_id == user.id)
        .first()
    )
    if existing:
        return {"joined": True, "group_id": grp.id}
    if not grp.is_public:
        raise HTTPException(status_code=403, detail="This study group is invite-only.")

    mem = StudyGroupMember(
        id=f"gm-{uuid.uuid4().hex[:12]}",
        group_id=grp.id,
        user_id=user.id,
        role="member",
    )
    db.add(mem)
    db.add(
        CommunityMessage(
            id=f"cmsg-{uuid.uuid4().hex[:12]}",
            room_type="group",
            room_id=_group_room_id(grp.id),
            sender_id=user.id,
            message_type="system",
            content=f"{user.full_name} joined the study group.",
        )
    )
    db.commit()
    return {"joined": True, "group_id": grp.id}


@router.post("/groups/{group_id}/invite")
def invite_to_group(
    group_id: str,
    req: InviteGroupBody,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    _assert_room_access(db, user, "group", group_id)
    existing_uids = {
        m.user_id for m in db.query(StudyGroupMember).filter(StudyGroupMember.group_id == group_id).all()
    }
    added_names: List[str] = []
    for uid in req.user_ids[:20]:
        if uid in existing_uids:
            continue
        target = db.query(User).filter(User.id == uid).first()
        if not target:
            continue
        existing_uids.add(uid)
        db.add(
            StudyGroupMember(
                id=f"gm-{uuid.uuid4().hex[:12]}",
                group_id=group_id,
                user_id=uid,
                role="member",
            )
        )
        added_names.append(target.full_name)

    if added_names:
        db.add(
            CommunityMessage(
                id=f"cmsg-{uuid.uuid4().hex[:12]}",
                room_type="group",
                room_id=_group_room_id(group_id),
                sender_id=user.id,
                message_type="system",
                content=f"{user.full_name} added {', '.join(added_names)} to the group.",
            )
        )
    db.commit()
    return {"added_count": len(added_names), "added_names": added_names}


@router.post("/groups/{group_id}/leave")
def leave_group(
    group_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    mem = (
        db.query(StudyGroupMember)
        .filter(StudyGroupMember.group_id == group_id, StudyGroupMember.user_id == user.id)
        .first()
    )
    if not mem:
        raise HTTPException(status_code=404, detail="You are not in this study group.")
    db.delete(mem)
    db.add(
        CommunityMessage(
            id=f"cmsg-{uuid.uuid4().hex[:12]}",
            room_type="group",
            room_id=_group_room_id(group_id),
            sender_id=user.id,
            message_type="system",
            content=f"{user.full_name} left the study group.",
        )
    )
    db.commit()
    return {"left": True, "group_id": group_id}


@router.get("/messages/{room_type}/{target_id}")
def get_room_messages(
    room_type: str,
    target_id: str,
    limit: int = Query(80, ge=1, le=200),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    room_meta = _assert_room_access(db, user, room_type, target_id)
    msgs = (
        db.query(CommunityMessage)
        .filter(CommunityMessage.room_id == room_meta["room_id"])
        .order_by(CommunityMessage.created_at.desc())
        .limit(limit)
        .all()
    )
    msgs.reverse()
    sender_ids = {m.sender_id for m in msgs}
    user_map = (
        {u.id: u for u in db.query(User).filter(User.id.in_(sender_ids)).all()}
        if sender_ids
        else {}
    )
    return {
        "room_id": room_meta["room_id"],
        "room_type": room_type,
        "room_title": room_meta["title"],
        "messages": [_serialize_message(m, user_map) for m in msgs],
    }


@router.post("/messages/{room_type}/{target_id}")
def send_room_message(
    room_type: str,
    target_id: str,
    req: SendMessageBody,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    room_meta = _assert_room_access(db, user, room_type, target_id)
    text_body = req.content.strip()
    if not text_body:
        raise HTTPException(status_code=400, detail="Message cannot be empty.")

    msg = CommunityMessage(
        id=f"cmsg-{uuid.uuid4().hex[:12]}",
        room_type=room_type,
        room_id=room_meta["room_id"],
        sender_id=user.id,
        message_type="text",
        content=text_body[:2000],
    )
    db.add(msg)
    db.commit()
    db.refresh(msg)
    return _serialize_message(msg, {user.id: user})


@router.post("/calls/join")
def join_or_start_study_call(
    req: JoinStudyCallBody,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    settings = get_settings()
    if not settings.stream_api_key or not settings.stream_api_secret:
        raise HTTPException(status_code=503, detail="Live study calls are not configured on this server.")

    room_meta = _assert_room_access(db, user, req.room_type, req.target_id)
    media_mode = "audio" if req.media_mode == "audio" else "video"

    from getstream import Stream
    from getstream.models import UserRequest

    client = Stream(api_key=settings.stream_api_key, api_secret=settings.stream_api_secret)
    stream_user_id = _safe_stream_id(user.id)
    call_type = "default"
    # Deterministic call_id per DM or Group so all study partners/members land in the EXACT same call room!
    call_id = _safe_stream_id(f"study-{room_meta['room_id']}")

    try:
        client.upsert_users(
            UserRequest(
                id=stream_user_id,
                name=user.full_name or "Medical Student",
                role="user",
            )
        )
        call = client.video.call(call_type, call_id)
        call.get_or_create(
            data={
                "created_by_id": stream_user_id,
                "custom": {
                    "room_type": req.room_type,
                    "room_id": room_meta["room_id"],
                    "room_title": room_meta["title"],
                },
            }
        )
        stream_token = client.create_token(stream_user_id, expiration=7200)
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Could not connect to study call server: {exc}")

    # Mark active call on StudyGroup & optionally drop a live "Join Call" invite card into the chat!
    if req.room_type == "group" and room_meta.get("group"):
        grp: StudyGroup = room_meta["group"]
        grp.active_call_id = call_id
        grp.active_call_started_by = user.full_name
        grp.active_call_started_at = datetime.now(timezone.utc)
        db.add(grp)

    if req.notify_chat:
        invite_msg = CommunityMessage(
            id=f"cmsg-{uuid.uuid4().hex[:12]}",
            room_type=req.room_type,
            room_id=room_meta["room_id"],
            sender_id=user.id,
            message_type="call_invite",
            content=f"{user.full_name} started a live {'Video' if media_mode == 'video' else 'Voice'} Study Call",
            metadata_json={
                "call_id": call_id,
                "call_type": call_type,
                "media_mode": media_mode,
                "room_type": req.room_type,
                "target_id": req.target_id,
            },
        )
        db.add(invite_msg)

    db.commit()

    return {
        "stream_api_key": settings.stream_api_key,
        "stream_user_id": stream_user_id,
        "stream_user_name": user.full_name or "Medical Student",
        "stream_token": stream_token,
        "call_type": call_type,
        "call_id": call_id,
        "room_type": req.room_type,
        "target_id": req.target_id,
        "room_title": room_meta["title"],
        "media_mode": media_mode,
    }


@router.post("/calls/end")
def end_study_call(
    req: EndStudyCallBody,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    room_meta = _assert_room_access(db, user, req.room_type, req.target_id)
    if req.room_type == "group" and room_meta.get("group"):
        grp: StudyGroup = room_meta["group"]
        grp.active_call_id = None
        grp.active_call_started_by = None
        grp.active_call_started_at = None
        db.add(grp)
        db.commit()
    return {"ended": True}
