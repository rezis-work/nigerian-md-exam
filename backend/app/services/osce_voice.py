"""
Live GetStream Video/Audio + OpenAI Realtime (`gpt-realtime-2.1-mini`) OSCE Call Engine
& Automatic Mentor Council Board Debrief Integration.

Architecture:
  - Student joins a GetStream Video/Audio call (`@stream-io/video-react-sdk`) with a server-minted token.
  - Backend bridges Stream Edge <-> OpenAI Realtime (`gpt-realtime-2.1-mini`) via `call.connect_openai(...)`
    using ONLY the app's OPENAI_API_KEY + STREAM_API_KEY / STREAM_API_SECRET.
  - Both student speech (`gpt-4o-mini-transcribe`) and AI patient/examiner speech are captured live into
    `OsceSession.transcript` in Postgres.
  - When the call ends, our `gpt-6.2-sol-healthcare` OSCE Examiner Graph grades the full spoken transcript
    and automatically shares a structured clinical debrief onto the Shared Mentor Board for Dr. Ada,
    Prof. Emeka, and Tunde + updates StudentMemoryProfile & Qdrant episodic memory.
"""
import asyncio
from dataclasses import dataclass, field
from datetime import datetime, timezone
import logging
import re
import uuid
from typing import Any, Dict, List, Optional

from sqlalchemy.orm import Session

from app.config import get_settings
from app.db import MentorBoardPost, OsceSession, SessionLocal, User
from app.graphs.mentor_council_graph import get_or_create_memory_profile
from app.graphs.osce_graph import get_station_persona
from app.services.qdrant_store import qdrant_store

logger = logging.getLogger("medprep.osce_voice")

MAX_VOICE_CALL_SECONDS = 720  # 12-minute hard safety cap (OSCE stations are 5 min)


@dataclass
class ActiveVoiceCall:
    session_id: str
    user_id: str
    call_type: str
    call_id: str
    agent_user_id: str
    agent_role: str
    station_title: str
    opening_prompt: str
    status: str = "connecting"  # connecting | ready | active | ended | error
    error: Optional[str] = None
    transcript: List[Dict[str, str]] = field(default_factory=list)
    started_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    greeted: bool = False
    ready_event: asyncio.Event = field(default_factory=asyncio.Event)
    stop_event: asyncio.Event = field(default_factory=asyncio.Event)
    greet_event: asyncio.Event = field(default_factory=asyncio.Event)
    task: Optional[asyncio.Task] = None


_ACTIVE_CALLS: Dict[str, ActiveVoiceCall] = {}


def is_voice_osce_configured() -> bool:
    s = get_settings()
    return bool(s.stream_api_key and s.stream_api_secret and s.openai_api_key)


def _pick_voice_for_station(station: Dict[str, Any]) -> str:
    persona = (get_station_persona(station) + " " + str(station.get("candidate_instructions", ""))).lower()
    role = str(station.get("ai_role", "")).lower()
    if "examiner" in role or "professor" in role or "consultant" in role:
        return "cedar"
    female_cues = ["mrs.", "woman", "mother", "pregnant", "primigravida", "girl", "female", "chidinma", "amina", "ngozi", "lady"]
    male_cues = ["mr.", "man", "father", "boy", "male", "ibrahim", "emeka", "musa", "okada"]
    f_score = sum(1 for c in female_cues if c in persona)
    m_score = sum(1 for c in male_cues if c in persona)
    if f_score >= m_score:
        return "marin"
    return "ash"


def _build_realtime_instructions(station: Dict[str, Any]) -> str:
    role = station.get("ai_role") or "Standardized Patient"
    persona = get_station_persona(station)
    vitals = station.get("vital_signs") or {}
    vitals_str = ", ".join(f"{k}: {v}" for k, v in vitals.items()) if vitals else "Not specified"
    opening = station.get("opening_prompt") or "Good morning doctor, thank you for seeing me."
    is_examiner = "examiner" in role.lower()

    return (
        f"You are roleplaying LIVE ON A VOICE/VIDEO CALL as a **{role}** in a timed 5-minute Nigerian medical exam OSCE/Viva station.\n"
        f"Station Title: {station.get('title', 'Clinical OSCE Station')}\n"
        f"Subject: {station.get('subject', 'Clinical Medicine')} ({station.get('station_type', 'OSCE')})\n"
        f"Patient/Examiner Persona & Script:\n{persona}\n"
        f"Vital Signs / Clinical Findings (share ONLY if the candidate specifically asks/examines): {vitals_str}\n"
        f"Suggested Opening Line: {opening}\n\n"
        "STRICT SPOKEN OSCE RULES:\n"
        "1. Speak naturally, clearly, and concisely (1 to 3 short spoken sentences per turn) so the candidate has time to clerk you within 5 minutes.\n"
        "2. Stay 100% in character with authentic, respectful Nigerian clinical context.\n"
        + (
            "3. As an External Examiner, briefly acknowledge strong points and ask one focused follow-up viva question at a time; never lecture.\n"
            if is_examiner
            else "3. As a Standardized Patient, NEVER volunteer the medical diagnosis or dump all symptoms at once — only answer what the candidate actually asks, and ask natural patient questions when appropriate.\n"
        )
        + "4. Never mention checklists, grading rubrics, AI, or that this is a simulation."
    )


def _persist_transcript_sync(session_id: str, transcript: List[Dict[str, str]]) -> None:
    try:
        with SessionLocal() as db:
            sess = db.query(OsceSession).filter(OsceSession.id == session_id).first()
            if sess and sess.status != "completed":
                sess.transcript = list(transcript)
                db.add(sess)
                db.commit()
    except Exception as exc:
        logger.warning("Failed to persist live OSCE transcript for %s: %s", session_id, exc)


def _get_stream_client():
    from getstream import Stream

    s = get_settings()
    if not s.stream_api_key or not s.stream_api_secret:
        raise RuntimeError("GetStream credentials (STREAM_API_KEY / STREAM_API_SECRET) are not configured.")
    return Stream(api_key=s.stream_api_key, api_secret=s.stream_api_secret)


def _safe_stream_id(raw: str) -> str:
    cleaned = re.sub(r"[^a-zA-Z0-9_-]", "-", raw or "student")
    return cleaned[:48] or "student"


async def _run_realtime_bridge(
    active: ActiveVoiceCall,
    station: Dict[str, Any],
) -> None:
    settings = get_settings()
    client = _get_stream_client()
    call = client.video.call(active.call_type, active.call_id)
    voice = _pick_voice_for_station(station)
    instructions = _build_realtime_instructions(station)

    try:
        async with call.connect_openai(
            openai_api_key=settings.openai_api_key,
            agent_user_id=active.agent_user_id,
            model=settings.openai_realtime_model,
        ) as conn:
            await conn.send(
                {
                    "type": "session.update",
                    "session": {
                        "type": "realtime",
                        "instructions": instructions,
                        "audio": {
                            "input": {
                                "transcription": {"model": "gpt-4o-mini-transcribe"},
                                "turn_detection": {
                                    "type": "server_vad",
                                    "create_response": True,
                                    "interrupt_response": True,
                                },
                            },
                            "output": {"voice": voice},
                        },
                    },
                }
            )

            async def _greet_watcher():
                await active.greet_event.wait()
                if active.stop_event.is_set() or active.greeted:
                    return
                active.greeted = True
                try:
                    # Add a lightweight room-entry cue so OpenAI Realtime uses the FULL session.instructions
                    # (never overriding session.instructions with response.instructions!)
                    await conn.send(
                        {
                            "type": "conversation.item.create",
                            "item": {
                                "type": "message",
                                "role": "user",
                                "content": [
                                    {
                                        "type": "input_text",
                                        "text": (
                                            "[System cue: The Nigerian medical candidate has just knocked and walked into "
                                            "the OSCE consultation room. Speak your brief 1-2 sentence opening line strictly "
                                            f"in character as the {active.agent_role}. Example opening: \"{active.opening_prompt}\"]"
                                        ),
                                    }
                                ],
                            },
                        }
                    )
                    await conn.send({"type": "response.create"})
                except Exception as exc:
                    logger.warning("Could not trigger initial OSCE greeting for %s: %s", active.session_id, exc)

            async def _stop_watcher():
                await active.stop_event.wait()
                try:
                    await conn.close()
                except Exception:
                    pass

            greet_task = asyncio.create_task(_greet_watcher())
            stop_task = asyncio.create_task(_stop_watcher())

            try:
                async def _event_loop():
                    async for ev in conn:
                        if active.stop_event.is_set():
                            break
                        ev_type = getattr(ev, "type", "")
                        if ev_type == "session.updated":
                            active.status = "ready"
                            active.ready_event.set()
                        elif ev_type == "error":
                            err_obj = getattr(ev, "error", None)
                            msg = getattr(err_obj, "message", str(err_obj or "Realtime voice error"))
                            logger.error("OpenAI Realtime error (%s): %s", active.session_id, msg)
                            active.error = msg
                            if not active.ready_event.is_set():
                                active.status = "error"
                                active.ready_event.set()
                        elif ev_type == "conversation.item.input_audio_transcription.completed":
                            text = (getattr(ev, "transcript", "") or "").strip()
                            if text:
                                active.status = "active"
                                active.transcript.append(
                                    {
                                        "sender": "candidate",
                                        "role": "Candidate",
                                        "text": text,
                                        "timestamp": datetime.now(timezone.utc).isoformat(),
                                    }
                                )
                                await asyncio.to_thread(_persist_transcript_sync, active.session_id, active.transcript)
                        elif ev_type == "response.output_audio_transcript.done":
                            text = (getattr(ev, "transcript", "") or "").strip()
                            if text:
                                active.status = "active"
                                active.transcript.append(
                                    {
                                        "sender": "ai",
                                        "role": active.agent_role,
                                        "text": text,
                                        "timestamp": datetime.now(timezone.utc).isoformat(),
                                    }
                                )
                                await asyncio.to_thread(_persist_transcript_sync, active.session_id, active.transcript)

                await asyncio.wait_for(_event_loop(), timeout=MAX_VOICE_CALL_SECONDS)
            finally:
                greet_task.cancel()
                stop_task.cancel()
    except asyncio.TimeoutError:
        logger.info("Voice OSCE call %s hit safety timeout (%ds).", active.session_id, MAX_VOICE_CALL_SECONDS)
    except asyncio.CancelledError:
        pass
    except Exception as exc:
        logger.exception("Stream-OpenAI Realtime bridge failed for %s: %s", active.session_id, exc)
        active.error = str(exc)
        active.status = "error"
        active.ready_event.set()
    finally:
        if active.status != "error":
            active.status = "ended"
        active.ready_event.set()


async def start_voice_osce_call(
    session_id: str,
    user: User,
    station: Dict[str, Any],
) -> Dict[str, Any]:
    if not is_voice_osce_configured():
        raise RuntimeError("Live Voice OSCE is not configured (missing Stream or OpenAI API keys).")

    settings = get_settings()
    client = _get_stream_client()

    stream_user_id = _safe_stream_id(user.id)
    agent_user_id = _safe_stream_id(f"osce-ai-{session_id[:12]}")
    call_type = "default"
    call_id = _safe_stream_id(f"osce-{session_id}")
    agent_role = station.get("ai_role") or "Standardized Patient"

    def _provision_stream():
        from getstream.models import UserRequest

        # Ensure both student and simulated patient exist in Stream before creating the call
        client.upsert_users(
            UserRequest(
                id=stream_user_id,
                name=user.full_name or "Medical Candidate",
                role="user",
            ),
            UserRequest(
                id=agent_user_id,
                name=f"{agent_role} ({station.get('subject', 'OSCE')})",
                role="user",
            ),
        )

        call = client.video.call(call_type, call_id)
        call.get_or_create(
            data={
                "created_by_id": stream_user_id,
                "members": [
                    {"user_id": stream_user_id, "role": "call_member"},
                    {"user_id": agent_user_id, "role": "call_member"},
                ],
                "custom": {
                    "session_id": session_id,
                    "station_id": station.get("id") or station.get("item_id"),
                    "station_title": station.get("title", ""),
                },
            }
        )
        token = client.create_token(stream_user_id, expiration=3600)
        return token

    stream_token = await asyncio.to_thread(_provision_stream)

    # Stop any prior dangling bridge for the same session
    if session_id in _ACTIVE_CALLS:
        await stop_voice_osce_call(session_id)

    active = ActiveVoiceCall(
        session_id=session_id,
        user_id=user.id,
        call_type=call_type,
        call_id=call_id,
        agent_user_id=agent_user_id,
        agent_role=agent_role,
        station_title=station.get("title", "OSCE Station"),
        opening_prompt=station.get("opening_prompt")
        or "Good morning doctor, thank you for seeing me today.",
    )
    _ACTIVE_CALLS[session_id] = active
    active.task = asyncio.create_task(_run_realtime_bridge(active, station))

    # Wait briefly for OpenAI Realtime session.updated confirmation so agent is warm before student joins
    try:
        await asyncio.wait_for(active.ready_event.wait(), timeout=12.0)
    except asyncio.TimeoutError:
        logger.warning("Voice OSCE bridge %s still connecting after 12s", session_id)

    if active.status == "error":
        err = active.error or "Voice AI agent failed to join the Stream call."
        _ACTIVE_CALLS.pop(session_id, None)
        raise RuntimeError(err)

    return {
        "session_id": session_id,
        "stream_api_key": settings.stream_api_key,
        "stream_user_id": stream_user_id,
        "stream_user_name": user.full_name or "Medical Candidate",
        "stream_token": stream_token,
        "call_type": call_type,
        "call_id": call_id,
        "agent_user_id": agent_user_id,
        "agent_role": agent_role,
        "realtime_model": settings.openai_realtime_model,
        "status": active.status,
    }


def trigger_voice_greeting(session_id: str, user_id: str) -> Dict[str, Any]:
    active = _ACTIVE_CALLS.get(session_id)
    if not active or active.user_id != user_id:
        return {"ok": False, "status": "not_found"}
    active.greet_event.set()
    return {"ok": True, "status": active.status, "greeted": True}


def get_voice_call_snapshot(session_id: str, user_id: str, fallback_transcript: List[Dict[str, str]]) -> Dict[str, Any]:
    active = _ACTIVE_CALLS.get(session_id)
    if active and active.user_id == user_id:
        return {
            "active": active.status in ("connecting", "ready", "active"),
            "status": active.status,
            "error": active.error,
            "transcript": list(active.transcript),
            "turn_count": len(active.transcript),
        }
    return {
        "active": False,
        "status": "ended",
        "error": None,
        "transcript": list(fallback_transcript or []),
        "turn_count": len(fallback_transcript or []),
    }


async def stop_voice_osce_call(session_id: str) -> List[Dict[str, str]]:
    active = _ACTIVE_CALLS.pop(session_id, None)
    if not active:
        return []
    active.stop_event.set()
    if active.task and not active.task.done():
        active.task.cancel()
        try:
            await asyncio.wait_for(active.task, timeout=3.0)
        except Exception:
            pass
    # Best-effort end Stream call on server so room closes cleanly
    try:
        client = _get_stream_client()
        call = client.video.call(active.call_type, active.call_id)
        await asyncio.to_thread(call.end)
    except Exception:
        pass
    return list(active.transcript)


def share_osce_debrief_to_mentor_board(
    db: Session,
    user: User,
    sess: OsceSession,
    scorecard: Dict[str, Any],
    mode_label: str = "Live Voice/Video OSCE Call",
) -> Dict[str, Any]:
    """
    Post a structured OSCE Examiner Debrief onto the Shared Mentor Board (authored by Prof. Emeka
    for @ada and @tunde), update StudentMemoryProfile, and index an episodic memory in Qdrant
    so ALL 3 AI mentors immediately incorporate the student's OSCE performance & improvements.
    """
    score = float(scorecard.get("score_percent") or 0.0)
    passed = bool(scorecard.get("passed"))
    safety_failed = bool(scorecard.get("critical_safety_failed"))
    strengths = [str(s) for s in (scorecard.get("strengths") or []) if str(s).strip()][:3]
    improvements = [str(i) for i in (scorecard.get("top_improvements") or []) if str(i).strip()][:3]
    safety_triggers = [
        f["description"]
        for f in (scorecard.get("safety_results") or [])
        if f.get("triggered")
    ]
    next_action = str(scorecard.get("next_study_action") or "").strip()
    examiner_note = str(scorecard.get("examiner_feedback") or "").strip()

    verdict = (
        "AUTOMATIC FAIL (Critical Safety Omission)"
        if safety_failed
        else ("PASSED" if passed else "BELOW PASS MARK (<50%)")
    )
    tag = "safety_alert" if safety_failed else ("win" if (passed and score >= 70.0) else "clinical_gap")

    lines = [
        f"**{mode_label} Debrief — {sess.station_title}** ({sess.subject} • {sess.station_type})",
        f"**Result:** {score:.1f}% — **{verdict}** | Communication: {scorecard.get('communication_rating', 'Developing')}",
    ]
    if examiner_note:
        lines.append(f"**Examiner Summary:** {examiner_note}")
    if safety_triggers:
        lines.append("**Critical Safety Misses:** " + "; ".join(safety_triggers[:2]))
    if strengths:
        lines.append("**What Went Well:** " + " • ".join(strengths))
    if improvements:
        lines.append("**Improvements for @ada & @tunde to reinforce:** " + " • ".join(improvements))
    if next_action:
        lines.append(f"**Recommended Next Step:** {next_action}")

    board_content = "\n".join(lines)
    post = MentorBoardPost(
        id=f"bp-{uuid.uuid4().hex[:12]}",
        user_id=user.id,
        exam_track=sess.exam_track,
        thread_id=f"osce-debrief-{sess.id}",
        author_id="emeka",
        post_type="osce_debrief",
        tag=tag,
        content=board_content,
        model_used=str(scorecard.get("model_used") or "gpt-6.2-sol-healthcare"),
    )
    db.add(post)

    # Update persistent StudentMemoryProfile so Dr. Ada, Prof. Emeka & Tunde remember this call
    profile = get_or_create_memory_profile(db, user.id, sess.exam_track)
    cur_strengths = list(profile.strengths or [])
    cur_weaknesses = list(profile.weaknesses_and_traps or [])
    cur_wins = list(profile.recent_wins or [])

    if passed and score >= 65.0:
        win_entry = f"Passed {mode_label}: {sess.station_title} ({score:.0f}%)"
        cur_wins = [win_entry] + [w for w in cur_wins if w != win_entry]
        if strengths:
            st_entry = f"{sess.subject} OSCE: {strengths[0]}"
            if st_entry not in cur_strengths:
                cur_strengths = [st_entry] + cur_strengths
    if safety_failed and safety_triggers:
        trap_entry = f"OSCE Safety Trap ({sess.subject}): {safety_triggers[0]}"
        cur_weaknesses = [trap_entry] + [w for w in cur_weaknesses if w != trap_entry]
    elif improvements:
        imp_entry = f"OSCE Improvement ({sess.subject}): {improvements[0]}"
        if imp_entry not in cur_weaknesses:
            cur_weaknesses = [imp_entry] + cur_weaknesses

    profile.strengths = cur_strengths[:8]
    profile.weaknesses_and_traps = cur_weaknesses[:8]
    profile.recent_wins = cur_wins[:6]
    if safety_failed:
        profile.momentum_state = "needs_safety_review"
    elif passed and score >= 75.0:
        profile.momentum_state = "strong_momentum"
    elif profile.momentum_state == "fresh_starter":
        profile.momentum_state = "building_momentum"

    db.add(profile)
    db.commit()

    # Store episodic memory vector in Qdrant (non-blocking best-effort)
    try:
        qdrant_store.upsert_episodic_memory(
            memory_id=f"mem-osce-{sess.id}",
            owner_id=user.id,
            exam_track=sess.exam_track,
            agent_id="emeka",
            tag=tag,
            content=board_content,
            created_at=datetime.now(timezone.utc).isoformat(),
        )
    except Exception as exc:
        logger.warning("Qdrant episodic memory upsert skipped for OSCE %s: %s", sess.id, exc)

    return {
        "shared_to_mentor_board": True,
        "mentor_board_post_id": post.id,
        "mentor_board_tag": tag,
    }
