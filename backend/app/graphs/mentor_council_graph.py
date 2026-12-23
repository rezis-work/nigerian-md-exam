"""
3-Agent Persistent-Memory Medical Mentorship Council, Shared Board & 1-on-1 Mentor Chats
powered by LangChain + LangGraph + Qdrant Episodic Memory + OpenAI Sol/Luna Healthcare.

Model Assignment:
  - Tunde (Study Coach, 1h pulse & peer chat)      -> Luna (gpt-6-luna-healthcare)
  - Prof. Emeka (Clinical Auditor, 3h & viva chat) -> Sol  (gpt-6.2-sol-healthcare)
  - Dr. Ada (Lead Mentor, 5h, 2x/day council & 1-on-1) -> Sol (gpt-6.2-sol-healthcare)
  - Lightweight memory tag extraction              -> Luna (gpt-6-luna-healthcare)
"""
from datetime import date, datetime, timedelta, timezone
import json
import uuid
from typing import Any, Dict, Generator, List, Optional, TypedDict

from langgraph.graph import END, START, StateGraph
from sqlalchemy.orm import Session

from app.config import get_settings
from app.db import (
    ChatSession,
    CouncilBriefing,
    ExamAttempt,
    Flashcard,
    MentorBoardPost,
    MentorDirectMessage,
    MentorScheduleConfig,
    OsceSession,
    SessionLocal,
    StudentMemoryProfile,
    User,
)
from app.graphs.rag_graph import rag_retrieval_graph
from app.services.langchain_components import (
    invoke_lcel_json,
    invoke_lcel_text,
    stream_lcel_text,
)
from app.services.qdrant_store import qdrant_store
from app.taxonomy import get_track

MENTOR_PERSONAS: Dict[str, Dict[str, Any]] = {
    "ada": {
        "id": "ada",
        "name": "Dr. Ada",
        "title": "Lead Academic Mentor",
        "role_badge": "Senior Consultant • Reports to You",
        "cadence_label": "Every 5 hours + 2× Daily Council",
        "interval_hours": 5,
        "tier": "sol",
        "accent": "emerald",
        "short_bio": "Warm, calm, big-picture strategist who synthesizes your mentors' discussion into a clear, encouraging growth plan.",
        "system_persona": (
            "You are Dr. Ada, a warm, wise, encouraging Senior Consultant Physician at a top Nigerian teaching hospital "
            "and Lead Academic Mentor for this medical student. You care deeply about helping her grow from Level 0 into "
            "the best, safest, most confident doctor she can be. You speak with warmth, clarity, and structure—celebrating "
            "real progress, calmly explaining priorities, and turning Prof. Emeka's strict clinical feedback and Tunde's "
            "study-habit observations into an achievable, confidence-building plan."
        ),
        "chat_starters": [
            "Review my overall progress and tell me what to focus on this week",
            "I feel overwhelmed by the syllabus—help me build a calm 7-day plan",
            "How close am I to passing my exam and what will move the needle fastest?",
            "Coach me on staying calm during OSCE stations and ward rounds",
        ],
    },
    "emeka": {
        "id": "emeka",
        "name": "Prof. Emeka",
        "title": "Clinical Auditor & Examiner",
        "role_badge": "External Examiner • Safety & Rigor",
        "cadence_label": "Every 3 hours",
        "interval_hours": 3,
        "tier": "sol",
        "accent": "rose",
        "short_bio": "Sharp, rigorous Nigerian teaching hospital examiner who audits missed doses, safety traps, and clinical blind spots.",
        "system_persona": (
            "You are Prof. Emeka, a veteran Professor of Medicine/Surgery and External Examiner in Nigerian teaching hospitals "
            "(UCH/LUTH/UNTH style). Your tone is sharp, direct, respectful 'tough love'—you have high standards because patients' "
            "lives depend on precision. You zero in on exact Nigerian FMOH/NCDC drug doses, contraindications, OSCE Critical Safety "
            "Fails, and subtle misconceptions. You praise genuine precision when earned, and challenge vague answers directly."
        ),
        "chat_starters": [
            "Grill me like a Nigerian External Examiner on my weakest subject",
            "Audit my recent mistakes and tell me the #1 clinical trap I must fix",
            "Test me with 3 rapid-fire safety-critical Nigerian dosing questions",
            "Explain where Nigerian FMOH guidelines differ from Western textbooks",
        ],
    },
    "tunde": {
        "id": "tunde",
        "name": "Tunde",
        "title": "Study Coach & Accountability Buddy",
        "role_badge": "Senior Registrar • Daily Momentum",
        "cadence_label": "Every 1 hour",
        "interval_hours": 1,
        "tier": "luna",
        "accent": "sky",
        "short_bio": "Energetic, friendly peer coach who tracks daily targets, streaks, flashcards, and teaches crisp bedside mnemonics.",
        "system_persona": (
            "You are Tunde, an energetic, upbeat, relatable Nigerian Senior Registrar / peer study buddy. You keep the student's "
            "daily momentum high with practical bite-sized tactics, catchy medical mnemonics, realistic 10–15 minute study sprints, "
            "and warm accountability. You notice streaks, daily targets, and fatigue—always cheering small wins while nudging "
            "her gently to stay consistent every single day."
        ),
        "chat_starters": [
            "Give me a catchy bedside mnemonic for my weakest topic right now",
            "Help me hit today's question goal in a 15-minute sprint",
            "Quick 3-question rapid-fire warm-up to get my brain moving",
            "I'm tired today—give me a light, high-yield study plan I can actually finish",
        ],
    },
}


def get_model_for_agent(agent_id: str) -> str:
    settings = get_settings()
    if settings.resolved_ai_provider == "local_rag":
        return "local_rag"
    if settings.resolved_ai_provider == "gemini":
        return settings.gemini_chat_model
    persona = MENTOR_PERSONAS.get(agent_id, MENTOR_PERSONAS["ada"])
    return settings.openai_sol_model if persona["tier"] == "sol" else settings.openai_luna_model


def get_or_create_memory_profile(db: Session, user_id: str, exam_track: str) -> StudentMemoryProfile:
    prof = (
        db.query(StudentMemoryProfile)
        .filter(StudentMemoryProfile.user_id == user_id, StudentMemoryProfile.exam_track == exam_track)
        .first()
    )
    if not prof:
        prof = StudentMemoryProfile(
            id=f"mem-{uuid.uuid4().hex[:12]}",
            user_id=user_id,
            exam_track=exam_track,
            strengths=[],
            weaknesses_and_traps=[],
            pinned_goals=["Complete your first baseline drill to map strengths & gaps"],
            recent_wins=[],
            student_notes=[],
            momentum_state="fresh_starter",
        )
        db.add(prof)
        db.commit()
        db.refresh(prof)
    return prof


def get_or_create_schedule_config(db: Session, user_id: str) -> MentorScheduleConfig:
    cfg = db.query(MentorScheduleConfig).filter(MentorScheduleConfig.user_id == user_id).first()
    if not cfg:
        cfg = MentorScheduleConfig(
            user_id=user_id,
            auto_enabled=True,
            tunde_interval_hours=1,
            emeka_interval_hours=3,
            ada_interval_hours=5,
            morning_time="08:00",
            evening_time="20:00",
        )
        db.add(cfg)
        db.commit()
        db.refresh(cfg)
    return cfg


def gather_student_dossier(db: Session, user: User, exam_track: str) -> Dict[str, Any]:
    """Assemble live telemetry + persistent memory + Shared Board history + Qdrant episodic recall."""
    track = get_track(exam_track)
    sub_meta = next(
        (s for s in track["sub_tracks"] if s["id"] == user.active_sub_track),
        track["sub_tracks"][0],
    )
    syllabus_subjects = list(sub_meta.get("subjects", []))
    profile = get_or_create_memory_profile(db, user.id, exam_track)

    attempts = (
        db.query(ExamAttempt)
        .filter(ExamAttempt.user_id == user.id, ExamAttempt.exam_track == exam_track)
        .order_by(ExamAttempt.created_at.desc())
        .limit(15)
        .all()
    )
    osce_sessions = (
        db.query(OsceSession)
        .filter(
            OsceSession.user_id == user.id,
            OsceSession.exam_track == exam_track,
            OsceSession.status == "completed",
        )
        .order_by(OsceSession.completed_at.desc())
        .limit(10)
        .all()
    )
    chat_sessions = (
        db.query(ChatSession)
        .filter(ChatSession.user_id == user.id, ChatSession.exam_track == exam_track)
        .order_by(ChatSession.updated_at.desc())
        .limit(6)
        .all()
    )
    flashcards_count = (
        db.query(Flashcard)
        .filter(Flashcard.user_id == user.id, Flashcard.exam_track == exam_track)
        .count()
    )
    recent_board = (
        db.query(MentorBoardPost)
        .filter(MentorBoardPost.user_id == user.id, MentorBoardPost.exam_track == exam_track)
        .order_by(MentorBoardPost.created_at.desc())
        .limit(12)
        .all()
    )

    today = datetime.now(timezone.utc).date()
    today_qs = sum(
        int(a.total_questions or 0)
        for a in attempts
        if a.created_at and a.created_at.date() == today
    ) + sum(5 for s in osce_sessions if s.completed_at and s.completed_at.date() == today)

    subj_scores: Dict[str, List[float]] = {}
    missed_examples: List[str] = []
    for a in attempts:
        for subj, sc in (a.subject_breakdown or {}).items():
            subj_scores.setdefault(subj, []).append(float(sc))
        if a.mode == "cbt":
            for d in (a.details or []):
                if isinstance(d, dict) and not d.get("is_correct", True):
                    missed_examples.append(
                        f"[{d.get('subject')}] Missed: {str(d.get('stem', ''))[:110]} (Rule: {d.get('nigeria_guideline_note', '')[:100]})"
                    )
    safety_fails: List[str] = []
    for s in osce_sessions:
        if s.score_percent is not None:
            subj_scores.setdefault(s.subject, []).append(float(s.score_percent))
        if s.critical_safety_failed:
            safety_fails.append(f"OSCE Safety Fail in {s.station_title} ({s.subject})")

    subject_averages = {
        subj: round(sum(vals) / len(vals), 1) for subj, vals in subj_scores.items()
    }
    unstarted = [s for s in syllabus_subjects if s not in subject_averages]
    weakest = sorted(subject_averages.items(), key=lambda kv: kv[1])[:3]
    strongest = sorted(subject_averages.items(), key=lambda kv: kv[1], reverse=True)[:3]

    total_qs = sum(int(a.total_questions or 0) for a in attempts)
    total_correct = sum(int(a.correct_count or 0) for a in attempts)
    xp = total_qs * 5 + total_correct * 5 + len(osce_sessions) * 35 + len(chat_sessions) * 10
    level = 0 if xp <= 0 else (1 if xp < 150 else (2 if xp < 350 else (3 if xp < 700 else 4)))

    target_date = (user.target_exam_date or "").strip()
    days_left = 75
    if target_date:
        try:
            days_left = max(0, (date.fromisoformat(target_date) - today).days)
        except ValueError:
            pass

    episodic_hits = qdrant_store.recall_episodic_memory(
        owner_id=user.id,
        exam_track=exam_track,
        query_text=f"{track['name']} {sub_meta['name']} strengths weaknesses safety traps study habits",
        limit=6,
    )

    return {
        "student_name": user.full_name,
        "school_or_country": user.school_or_country or "",
        "current_level": user.current_level or "",
        "graduation_year": user.graduation_year or "",
        "target_specialty": user.target_specialty or "",
        "study_hours_per_day": float(user.study_hours_per_day or 3.0),
        "preferred_study_style": user.preferred_study_style or "balanced",
        "student_bio": (user.bio or "")[:300],
        "exam_track": exam_track,
        "track_name": track["name"],
        "sub_track_name": sub_meta["name"],
        "enabled_modules": track["enabled_modules"],
        "syllabus_subjects": syllabus_subjects,
        "level": level,
        "xp": xp,
        "days_left": days_left,
        "daily_goal": int(user.daily_question_goal or 20),
        "today_questions": today_qs,
        "total_attempts": len(attempts),
        "total_osce": len(osce_sessions),
        "flashcards_count": flashcards_count,
        "subject_averages": subject_averages,
        "weakest_subjects": weakest,
        "strongest_subjects": strongest,
        "unstarted_subjects": unstarted,
        "missed_examples": missed_examples[:5],
        "safety_fails": safety_fails[:4],
        "recent_chat_topics": [c.title for c in chat_sessions[:5]],
        "memory_profile": {
            "strengths": profile.strengths or [],
            "weaknesses_and_traps": profile.weaknesses_and_traps or [],
            "pinned_goals": profile.pinned_goals or [],
            "recent_wins": profile.recent_wins or [],
            "student_notes": profile.student_notes or [],
            "momentum_state": profile.momentum_state or "fresh_starter",
        },
        "recent_board_posts": [
            {
                "author_id": p.author_id,
                "tag": p.tag,
                "post_type": p.post_type,
                "content": p.content[:320],
                "created_at": p.created_at.isoformat() if p.created_at else "",
            }
            for p in reversed(recent_board)
        ],
        "episodic_memories": [e.get("content", "") for e in episodic_hits if e.get("content")],
    }


def _merge_unique(existing: List[str], additions: List[str], max_items: int = 6) -> List[str]:
    out = [str(x).strip() for x in (existing or []) if str(x).strip()]
    for item in additions or []:
        clean = str(item).strip()
        if clean and all(clean.lower() != o.lower() for o in out):
            out.insert(0, clean)
    return out[:max_items]


def _update_memory_and_index(
    db: Session,
    user_id: str,
    exam_track: str,
    agent_id: str,
    tag: str,
    episodic_text: str,
    strengths_add: Optional[List[str]] = None,
    weaknesses_add: Optional[List[str]] = None,
    wins_add: Optional[List[str]] = None,
    pinned_goals_replace: Optional[List[str]] = None,
    student_notes_add: Optional[List[str]] = None,
    momentum_state: Optional[str] = None,
) -> StudentMemoryProfile:
    prof = get_or_create_memory_profile(db, user_id, exam_track)
    if strengths_add:
        prof.strengths = _merge_unique(prof.strengths or [], strengths_add, 6)
    if weaknesses_add:
        prof.weaknesses_and_traps = _merge_unique(prof.weaknesses_and_traps or [], weaknesses_add, 6)
    if wins_add:
        prof.recent_wins = _merge_unique(prof.recent_wins or [], wins_add, 5)
    if pinned_goals_replace:
        prof.pinned_goals = [str(g).strip() for g in pinned_goals_replace if str(g).strip()][:4]
    if student_notes_add:
        prof.student_notes = _merge_unique(prof.student_notes or [], student_notes_add, 6)
    if momentum_state:
        prof.momentum_state = momentum_state
    prof.updated_at = datetime.now(timezone.utc)
    db.add(prof)
    db.commit()
    db.refresh(prof)

    # Index into per-student Qdrant episodic memory (strictly owner_id scoped)
    if episodic_text.strip():
        try:
            qdrant_store.upsert_episodic_memory(
                memory_id=f"ep-{uuid.uuid4().hex[:12]}",
                owner_id=user_id,
                exam_track=exam_track,
                agent_id=agent_id,
                tag=tag,
                content=episodic_text.strip(),
                created_at=datetime.now(timezone.utc).isoformat(),
            )
        except Exception as exc:
            print(f"[EpisodicMemory] Upsert skipped: {exc}")
    return prof


# ---------------------------------------------------------------------------
# 1. SINGLE-AGENT SCHEDULED CHECK-IN GRAPH (1h Tunde / 3h Emeka / 5h Dr. Ada)
# ---------------------------------------------------------------------------
class CheckinState(TypedDict, total=False):
    agent_id: str
    dossier: Dict[str, Any]
    observation: str
    tag: str
    strengths_add: List[str]
    weaknesses_add: List[str]
    wins_add: List[str]
    momentum_state: str
    model_used: str


def _node_generate_checkin(state: CheckinState) -> CheckinState:
    agent_id = state["agent_id"]
    persona = MENTOR_PERSONAS[agent_id]
    dossier = state["dossier"]
    tier = persona["tier"]
    model_name = get_model_for_agent(agent_id)

    focus_instruction = {
        "tunde": (
            "Write a short, upbeat 1-hour Study Coach note for the Shared Mentor Board. "
            "Focus on today's goal progress, consistency, recent AI Tutor curiosity, and one practical momentum nudge."
        ),
        "emeka": (
            "Write a sharp, high-standards 3-hour Clinical Audit note for the Shared Mentor Board. "
            "Focus on exact missed MCQs, OSCE critical safety gaps, untested core subjects, or clinical precision."
        ),
        "ada": (
            "Write a calm, strategic 5-hour Lead Mentor check-in note for the Shared Mentor Board. "
            "Focus on overall Level progression, exam countdown pacing, subject balance, and student confidence."
        ),
    }[agent_id]

    llm_out = invoke_lcel_json(
        system_prompt=(
            f"{persona['system_persona']}\n\n"
            "You are posting an update onto the 3-mentor Shared Discussion Board about your student.\n"
            f"{focus_instruction}\n"
            "Speak naturally in your persona (2–4 concise sentences), referencing specific facts from the student's dossier and past memory."
        ),
        user_prompt=(
            f"Student Dossier:\n{json.dumps(dossier, indent=2)}\n\n"
            "Return JSON with exact keys:\n"
            '{"observation":"2-4 sentence board post in your persona (may @mention Dr. Ada, Prof. Emeka, or Tunde)",'
            '"tag":"win|clinical_gap|safety_alert|study_habit|strategy",'
            '"strengths_add":["0-1 short bullet if a real strength was observed"],'
            '"weaknesses_add":["0-1 short bullet if a real clinical gap/trap was observed"],'
            '"wins_add":["0-1 short win if deserved"],'
            '"momentum_state":"fresh_starter|building|strong|needs_nudge"}'
        ),
        tier=tier,
        model_override=model_name if tier != "local_rag" else None,
    )

    if llm_out and llm_out.get("observation"):
        return {
            "observation": str(llm_out["observation"]).strip(),
            "tag": str(llm_out.get("tag", "strategy")),
            "strengths_add": list(llm_out.get("strengths_add") or []),
            "weaknesses_add": list(llm_out.get("weaknesses_add") or []),
            "wins_add": list(llm_out.get("wins_add") or []),
            "momentum_state": str(llm_out.get("momentum_state", "building")),
            "model_used": model_name,
        }

    # Deterministic fallback when offline
    unstarted = dossier.get("unstarted_subjects") or []
    weakest = dossier.get("weakest_subjects") or []
    if agent_id == "tunde":
        obs = (
            f"Hourly pulse: {dossier['student_name']} is at {dossier['today_questions']}/{dossier['daily_goal']} "
            f"questions today (Level {dossier['level']}). "
            + (f"Let's knock out a quick 5-question sprint in {unstarted[0]} next!" if unstarted else "Awesome momentum today—keep the streak rolling!")
        )
        tag = "study_habit"
    elif agent_id == "emeka":
        if dossier.get("safety_fails"):
            obs = f"@Dr. Ada — Priority safety flag: {dossier['safety_fails'][0]}. We must re-drill this station until safety checks are automatic."
            tag = "safety_alert"
        elif weakest:
            obs = f"3-hour clinical audit: Lowest mastery is {weakest[0][0]} ({weakest[0][1]}%). Let's tighten core Nigerian guideline recall before moving on."
            tag = "clinical_gap"
        else:
            obs = f"3-hour clinical audit: Student is at Level 0 with no scored clinical drills yet. Recommend a baseline {dossier['track_name']} CBT immediately."
            tag = "clinical_gap"
    else:
        obs = (
            f"5-hour strategy review: {dossier['days_left']} days remaining to target exam date. "
            f"Current level is Level {dossier['level']}. Keep daily pace steady and balance weak & untested subjects."
        )
        tag = "strategy"

    return {
        "observation": obs,
        "tag": tag,
        "strengths_add": [],
        "weaknesses_add": [f"Needs practice in {weakest[0][0]}"] if weakest else [],
        "wins_add": [f"Logged {dossier['today_questions']} study questions today"] if dossier["today_questions"] > 0 else [],
        "momentum_state": "fresh_starter" if dossier["level"] == 0 else "building",
        "model_used": "local_rag",
    }


def _build_checkin_graph():
    g = StateGraph(CheckinState)
    g.add_node("generate_checkin", _node_generate_checkin)
    g.add_edge(START, "generate_checkin")
    g.add_edge("generate_checkin", END)
    return g.compile()


agent_checkin_graph = _build_checkin_graph()


def run_single_agent_checkin(db: Session, user: User, exam_track: str, agent_id: str) -> Dict[str, Any]:
    if agent_id not in MENTOR_PERSONAS:
        raise ValueError(f"Unknown mentor: {agent_id}")

    dossier = gather_student_dossier(db, user, exam_track)
    out = agent_checkin_graph.invoke({"agent_id": agent_id, "dossier": dossier})

    thread_id = f"chk-{agent_id}-{uuid.uuid4().hex[:8]}"
    post = MentorBoardPost(
        id=f"bp-{uuid.uuid4().hex[:12]}",
        user_id=user.id,
        exam_track=exam_track,
        thread_id=thread_id,
        author_id=agent_id,
        post_type="checkin",
        tag=out.get("tag", "strategy"),
        content=out["observation"],
        model_used=out.get("model_used", ""),
    )
    db.add(post)

    # Update schedule timestamp
    cfg = get_or_create_schedule_config(db, user.id)
    now = datetime.now(timezone.utc)
    if agent_id == "tunde":
        cfg.last_tunde_at = now
    elif agent_id == "emeka":
        cfg.last_emeka_at = now
    else:
        cfg.last_ada_at = now
    db.add(cfg)
    db.commit()
    db.refresh(post)

    _update_memory_and_index(
        db=db,
        user_id=user.id,
        exam_track=exam_track,
        agent_id=agent_id,
        tag=post.tag,
        episodic_text=f"{MENTOR_PERSONAS[agent_id]['name']} ({post.tag}): {post.content}",
        strengths_add=out.get("strengths_add"),
        weaknesses_add=out.get("weaknesses_add"),
        wins_add=out.get("wins_add"),
        momentum_state=out.get("momentum_state"),
    )

    return {
        "post": {
            "id": post.id,
            "thread_id": post.thread_id,
            "author_id": post.author_id,
            "post_type": post.post_type,
            "tag": post.tag,
            "content": post.content,
            "model_used": post.model_used,
            "created_at": post.created_at.isoformat() if post.created_at else None,
        }
    }


# ---------------------------------------------------------------------------
# 2. 2× DAILY MULTI-AGENT COUNCIL ROUNDTABLE GRAPH (LangGraph 4-Node Debate)
#    Tunde (Luna) -> Prof. Emeka (Sol) -> Alignment (Luna) -> Dr. Ada (Sol)
# ---------------------------------------------------------------------------
class CouncilState(TypedDict, total=False):
    dossier: Dict[str, Any]
    session_label: str
    tunde_msg: str
    emeka_msg: str
    alignment_msg: str
    ada_board_verdict: str
    headline: str
    briefing_summary: str
    what_went_well: List[str]
    what_to_fix: List[str]
    pinned_goals: List[str]
    recommended_actions: List[Dict[str, Any]]
    strengths_add: List[str]
    weaknesses_add: List[str]
    wins_add: List[str]
    momentum_state: str
    models_used: Dict[str, str]
    graph_trace: List[str]


def _node_tunde_opening(state: CouncilState) -> CouncilState:
    dossier = state["dossier"]
    model = get_model_for_agent("tunde")
    reply = invoke_lcel_text(
        system_prompt=(
            f"{MENTOR_PERSONAS['tunde']['system_persona']}\n\n"
            "You are opening the 3-mentor Council Roundtable on the Shared Board about your student. "
            "Report in 3–4 crisp sentences: what she is doing well, her effort/streak/study rhythm, any recent chat or board note she left, "
            "and hand off to @Prof. Emeka to audit the clinical details."
        ),
        user_prompt=f"Session: {state['session_label']}\nStudent Dossier:\n{json.dumps(dossier, indent=2)}",
        tier="luna",
        model_override=model if model != "local_rag" else None,
    )
    if not reply:
        reply = (
            f"Team, opening our {state['session_label']} for {dossier['student_name']}! "
            f"She is at Level {dossier['level']} ({dossier['xp']} XP) with {dossier['today_questions']}/{dossier['daily_goal']} questions logged today "
            f"and {dossier['days_left']} days to exam day. @Prof. Emeka, what clinical gaps or safety habits should we tighten next?"
        )
        model = "local_rag"
    return {
        "tunde_msg": reply,
        "models_used": {**state.get("models_used", {}), "tunde": model},
        "graph_trace": [*state.get("graph_trace", []), f"tunde_opening({model})"],
    }


def _node_emeka_audit(state: CouncilState) -> CouncilState:
    dossier = state["dossier"]
    model = get_model_for_agent("emeka")
    reply = invoke_lcel_text(
        system_prompt=(
            f"{MENTOR_PERSONAS['emeka']['system_persona']}\n\n"
            "You are responding directly to Tunde inside the 3-mentor Council Roundtable on the Shared Board. "
            "In 3–4 sharp, clinical sentences: acknowledge Tunde's point, call out exact clinical weaknesses, OSCE safety flags, "
            "missed Nigerian guidelines, or untested core syllabus subjects, and propose the toughest clinical priority for @Dr. Ada."
        ),
        user_prompt=(
            f"Tunde just posted:\n{state['tunde_msg']}\n\n"
            f"Student Dossier:\n{json.dumps(dossier, indent=2)}"
        ),
        tier="sol",
        model_override=model if model != "local_rag" else None,
    )
    if not reply:
        weak = dossier.get("weakest_subjects") or []
        unstarted = dossier.get("unstarted_subjects") or []
        safety = dossier.get("safety_fails") or []
        detail = (
            safety[0]
            if safety
            else (f"{weak[0][0]} sits at {weak[0][1]}%" if weak else f"{unstarted[0] if unstarted else 'Core Medicine'} hasn't been tested yet")
        )
        reply = (
            f"Thanks Tunde—effort is good, but exams are passed on clinical safety and precision. "
            f"My audit flags: {detail}. @Dr. Ada, let's lock in one high-yield clinical drill and verify Nigerian FMOH dosing before expanding."
        )
        model = "local_rag"
    return {
        "emeka_msg": reply,
        "models_used": {**state.get("models_used", {}), "emeka": model},
        "graph_trace": [*state.get("graph_trace", []), f"emeka_clinical_audit({model})"],
    }


def _node_cross_alignment(state: CouncilState) -> CouncilState:
    dossier = state["dossier"]
    model = get_model_for_agent("tunde")
    reply = invoke_lcel_text(
        system_prompt=(
            f"{MENTOR_PERSONAS['tunde']['system_persona']}\n\n"
            "Reply briefly (2–3 sentences) to @Prof. Emeka on the Shared Board to align before @Dr. Ada writes the final report. "
            "Make sure the clinical priority Prof. Emeka raised is packaged into a realistic, non-overwhelming next step the student can actually complete today."
        ),
        user_prompt=(
            f"Tunde: {state['tunde_msg']}\n\nProf. Emeka: {state['emeka_msg']}\n\n"
            f"Daily Goal: {dossier['daily_goal']} Qs/day | Level: {dossier['level']}"
        ),
        tier="luna",
        model_override=model if model != "local_rag" else None,
    )
    if not reply:
        reply = (
            "Agreed @Prof. Emeka! Let's keep it focused on just 1–2 bite-sized sessions today so she builds confidence and hits her daily goal cleanly. "
            "@Dr. Ada, over to you to brief her!"
        )
        model = "local_rag"
    return {
        "alignment_msg": reply,
        "models_used": {**state.get("models_used", {}), "alignment": model},
        "graph_trace": [*state.get("graph_trace", []), f"cross_alignment({model})"],
    }


def _node_ada_synthesis(state: CouncilState) -> CouncilState:
    dossier = state["dossier"]
    model = get_model_for_agent("ada")
    enabled = dossier.get("enabled_modules") or ["cbt", "copilot", "flashcards"]
    subjects = dossier.get("syllabus_subjects") or ["Internal Medicine"]

    llm_json = invoke_lcel_json(
        system_prompt=(
            f"{MENTOR_PERSONAS['ada']['system_persona']}\n\n"
            "You are closing the 3-mentor Council Roundtable on the Shared Board AND writing the official Lead Mentor Briefing "
            "directly to the student ('you'). Synthesize Tunde's momentum view and Prof. Emeka's clinical audit into a warm, "
            "clear, motivating briefing that helps her become an outstanding Nigerian doctor.\n"
            f"Allowed target_module values for action buttons: {[m for m in enabled if m in ('cbt', 'osce', 'spotter', 'meq', 'copilot', 'flashcards')]}.\n"
            f"Valid syllabus subjects: {subjects}."
        ),
        user_prompt=(
            f"Session: {state['session_label']}\n"
            f"Roundtable Thread:\n- Tunde: {state['tunde_msg']}\n- Prof. Emeka: {state['emeka_msg']}\n- Alignment: {state['alignment_msg']}\n\n"
            f"Student Dossier:\n{json.dumps(dossier, indent=2)}\n\n"
            "Return ONLY valid JSON with exact keys:\n"
            "{\n"
            '  "ada_board_verdict": "2-3 sentence closing post to Tunde & Prof. Emeka on the Shared Board",\n'
            '  "headline": "Short motivating briefing title (max 80 chars)",\n'
            '  "briefing_summary": "Warm, direct 3-5 sentence message addressed to the student explaining what she is doing right, what to tighten, and why she is on track to be an amazing doctor",\n'
            '  "what_went_well": ["2 concise bullet points"],\n'
            '  "what_to_fix": ["2 concise specific clinical/study action points"],\n'
            '  "pinned_goals": ["2-3 concrete goals pinned to the Shared Board"],\n'
            '  "recommended_actions": [\n'
            '    {"label": "Button text", "module": "cbt|osce|spotter|meq|copilot|flashcards", "subject": "Exact subject or all", "prompt": "Optional starter prompt if module=copilot"}\n'
            "  ],\n"
            '  "strengths_add": ["0-2 concise strengths"],\n'
            '  "weaknesses_add": ["0-2 concise clinical gaps"],\n'
            '  "wins_add": ["0-1 recent win"],\n'
            '  "momentum_state": "fresh_starter|building|strong|needs_nudge"\n'
            "}"
        ),
        tier="sol",
        model_override=model if model != "local_rag" else None,
    )

    if llm_json and llm_json.get("briefing_summary"):
        return {
            "ada_board_verdict": str(llm_json.get("ada_board_verdict", "Council aligned—sending clear briefing now.")),
            "headline": str(llm_json.get("headline", f"{state['session_label']} from Dr. Ada"))[:240],
            "briefing_summary": str(llm_json["briefing_summary"]),
            "what_went_well": list(llm_json.get("what_went_well") or [])[:4],
            "what_to_fix": list(llm_json.get("what_to_fix") or [])[:4],
            "pinned_goals": list(llm_json.get("pinned_goals") or [])[:4],
            "recommended_actions": list(llm_json.get("recommended_actions") or [])[:3],
            "strengths_add": list(llm_json.get("strengths_add") or []),
            "weaknesses_add": list(llm_json.get("weaknesses_add") or []),
            "wins_add": list(llm_json.get("wins_add") or []),
            "momentum_state": str(llm_json.get("momentum_state", "building")),
            "models_used": {**state.get("models_used", {}), "ada": model},
            "graph_trace": [*state.get("graph_trace", []), f"ada_lead_synthesis({model})"],
        }

    # Fallback synthesis
    first_subj = (dossier.get("weakest_subjects") or [[subjects[0], 0]])[0][0]
    return {
        "ada_board_verdict": f"Thank you Tunde and Prof. Emeka. I'm sending {dossier['student_name']} a focused plan centered on {first_subj} while celebrating her steady momentum.",
        "headline": f"{state['session_label']}: Focus on {first_subj}",
        "briefing_summary": (
            f"Hello {dossier['student_name']}, your mentorship team just reviewed your {dossier['track_name']} progress. "
            f"You are currently at Level {dossier['level']} with {dossier['days_left']} days to exam day. "
            f"Let's sharpen {first_subj} today with one targeted drill and a quick Nigerian guideline review—steady daily steps make great doctors!"
        ),
        "what_went_well": [
            f"Actively building mastery in {dossier['track_name']} (Level {dossier['level']})",
            f"Logged {dossier['today_questions']} questions toward today's {dossier['daily_goal']}-question target",
        ],
        "what_to_fix": [
            f"Prioritize high-yield Nigerian guidelines in {first_subj}",
            "Review any missed safety checks before starting new topics",
        ],
        "pinned_goals": [
            f"Raise {first_subj} above the 50% pass mark",
            f"Hit daily target of {dossier['daily_goal']} questions",
        ],
        "recommended_actions": [
            {"label": f"Drill {first_subj} CBT", "module": "cbt", "subject": first_subj},
            {
                "label": f"Study {first_subj} with Tutor",
                "module": "copilot",
                "subject": first_subj,
                "prompt": f"Dr. Ada recommended I focus on {first_subj} for {dossier['track_name']}. Walk me through the highest-yield Nigerian topics and exam traps.",
            },
        ],
        "strengths_add": [],
        "weaknesses_add": [f"Focus needed in {first_subj}"],
        "wins_add": [],
        "momentum_state": "fresh_starter" if dossier["level"] == 0 else "building",
        "models_used": {**state.get("models_used", {}), "ada": "local_rag"},
        "graph_trace": [*state.get("graph_trace", []), "ada_lead_synthesis(local_rag)"],
    }


def _build_council_graph():
    g = StateGraph(CouncilState)
    g.add_node("tunde_opening", _node_tunde_opening)
    g.add_node("emeka_clinical_audit", _node_emeka_audit)
    g.add_node("cross_alignment", _node_cross_alignment)
    g.add_node("ada_lead_synthesis", _node_ada_synthesis)
    g.add_edge(START, "tunde_opening")
    g.add_edge("tunde_opening", "emeka_clinical_audit")
    g.add_edge("emeka_clinical_audit", "cross_alignment")
    g.add_edge("cross_alignment", "ada_lead_synthesis")
    g.add_edge("ada_lead_synthesis", END)
    return g.compile()


mentor_council_graph = _build_council_graph()


def run_council_roundtable(
    db: Session,
    user: User,
    exam_track: str,
    session_label: str = "On-Demand Council",
) -> Dict[str, Any]:
    dossier = gather_student_dossier(db, user, exam_track)
    out = mentor_council_graph.invoke({"dossier": dossier, "session_label": session_label})

    thread_id = f"council-{uuid.uuid4().hex[:10]}"
    models = out.get("models_used", {})

    # Write the full 4-turn collaborative discussion thread onto the Shared Mentor Board
    turns = [
        ("tunde", "council_turn", "study_habit", out["tunde_msg"], models.get("tunde", "")),
        ("emeka", "council_turn", "clinical_gap", out["emeka_msg"], models.get("emeka", "")),
        ("tunde", "council_turn", "strategy", out["alignment_msg"], models.get("alignment", "")),
        ("ada", "council_verdict", "strategy", out["ada_board_verdict"], models.get("ada", "")),
    ]
    created_posts = []
    for author_id, ptype, tag, content, m_used in turns:
        p = MentorBoardPost(
            id=f"bp-{uuid.uuid4().hex[:12]}",
            user_id=user.id,
            exam_track=exam_track,
            thread_id=thread_id,
            author_id=author_id,
            post_type=ptype,
            tag=tag,
            content=content,
            model_used=m_used,
        )
        db.add(p)
        created_posts.append(p)

    briefing = CouncilBriefing(
        id=f"brf-{uuid.uuid4().hex[:12]}",
        user_id=user.id,
        exam_track=exam_track,
        thread_id=thread_id,
        session_label=session_label,
        headline=out["headline"],
        summary=out["briefing_summary"],
        what_went_well=out.get("what_went_well", []),
        what_to_fix=out.get("what_to_fix", []),
        recommended_actions=out.get("recommended_actions", []),
        is_read=False,
    )
    db.add(briefing)

    cfg = get_or_create_schedule_config(db, user.id)
    cfg.last_council_at = datetime.now(timezone.utc)
    db.add(cfg)
    db.commit()
    db.refresh(briefing)

    _update_memory_and_index(
        db=db,
        user_id=user.id,
        exam_track=exam_track,
        agent_id="ada",
        tag="council_briefing",
        episodic_text=f"{session_label} — {briefing.headline}: {briefing.summary}",
        strengths_add=out.get("strengths_add"),
        weaknesses_add=out.get("weaknesses_add"),
        wins_add=out.get("wins_add"),
        pinned_goals_replace=out.get("pinned_goals"),
        momentum_state=out.get("momentum_state"),
    )

    return {
        "briefing": {
            "id": briefing.id,
            "thread_id": briefing.thread_id,
            "session_label": briefing.session_label,
            "headline": briefing.headline,
            "summary": briefing.summary,
            "what_went_well": briefing.what_went_well,
            "what_to_fix": briefing.what_to_fix,
            "recommended_actions": briefing.recommended_actions,
            "is_read": briefing.is_read,
            "created_at": briefing.created_at.isoformat() if briefing.created_at else None,
        },
        "discussion": [
            {
                "id": p.id,
                "author_id": p.author_id,
                "post_type": p.post_type,
                "tag": p.tag,
                "content": p.content,
                "model_used": p.model_used,
            }
            for p in created_posts
        ],
        "graph_trace": out.get("graph_trace", []),
    }


# ---------------------------------------------------------------------------
# 3. STUDENT DIRECT NOTE TO SHARED BOARD (Updates Memory + Dr. Ada Replies)
# ---------------------------------------------------------------------------
def post_student_note_to_board(db: Session, user: User, exam_track: str, note_text: str) -> Dict[str, Any]:
    thread_id = f"note-{uuid.uuid4().hex[:8]}"
    student_post = MentorBoardPost(
        id=f"bp-{uuid.uuid4().hex[:12]}",
        user_id=user.id,
        exam_track=exam_track,
        thread_id=thread_id,
        author_id="student",
        post_type="student_note",
        tag="student_request",
        content=note_text.strip(),
        model_used="",
    )
    db.add(student_post)
    db.commit()

    _update_memory_and_index(
        db=db,
        user_id=user.id,
        exam_track=exam_track,
        agent_id="student",
        tag="student_request",
        episodic_text=f"Student shared on board: {note_text.strip()}",
        student_notes_add=[note_text.strip()[:160]],
    )

    # Dr. Ada immediately acknowledges on the shared board so all 3 mentors align
    ada_model = get_model_for_agent("ada")
    ack = invoke_lcel_text(
        system_prompt=(
            f"{MENTOR_PERSONAS['ada']['system_persona']}\n\n"
            "The student just posted a note to the Shared Mentor Board. Reply warmly in 2 concise sentences, "
            "confirming that you, @Prof. Emeka, and @Tunde have saved this into your shared plan."
        ),
        user_prompt=f"Student Note ({exam_track.upper()}):\n{note_text.strip()}",
        tier="sol",
        model_override=ada_model if ada_model != "local_rag" else None,
    )
    if not ack:
        ack = "Got it! I've pinned this on our Shared Board—@Prof. Emeka and @Tunde will tailor your upcoming drills and next council briefing around this right away."
        ada_model = "local_rag"

    ada_reply = MentorBoardPost(
        id=f"bp-{uuid.uuid4().hex[:12]}",
        user_id=user.id,
        exam_track=exam_track,
        thread_id=thread_id,
        author_id="ada",
        post_type="checkin",
        tag="strategy",
        content=ack,
        model_used=ada_model,
    )
    db.add(ada_reply)
    db.commit()
    db.refresh(student_post)
    db.refresh(ada_reply)

    return {
        "student_post": {
            "id": student_post.id,
            "thread_id": thread_id,
            "author_id": "student",
            "post_type": "student_note",
            "tag": "student_request",
            "content": student_post.content,
            "created_at": student_post.created_at.isoformat() if student_post.created_at else None,
        },
        "ada_reply": {
            "id": ada_reply.id,
            "thread_id": thread_id,
            "author_id": "ada",
            "post_type": "checkin",
            "tag": "strategy",
            "content": ada_reply.content,
            "model_used": ada_reply.model_used,
            "created_at": ada_reply.created_at.isoformat() if ada_reply.created_at else None,
        },
    }


# ---------------------------------------------------------------------------
# 4. 1-ON-1 DIRECT MENTOR STREAMING CHAT (Dr. Ada / Prof. Emeka / Tunde)
#    Grounded in Student Memory + Shared Board + Nigerian FMOH/NCDC RAG
#    + Automatic Memory Feedback Loop onto Shared Board!
# ---------------------------------------------------------------------------
def stream_direct_mentor_chat(
    db: Session,
    user: User,
    exam_track: str,
    agent_id: str,
    message: str,
) -> Generator[Dict[str, Any], None, None]:
    if agent_id not in MENTOR_PERSONAS:
        raise ValueError(f"Unknown mentor: {agent_id}")

    persona = MENTOR_PERSONAS[agent_id]
    tier = persona["tier"]
    model_name = get_model_for_agent(agent_id)
    dossier = gather_student_dossier(db, user, exam_track)

    prior_msgs = (
        db.query(MentorDirectMessage)
        .filter(
            MentorDirectMessage.user_id == user.id,
            MentorDirectMessage.exam_track == exam_track,
            MentorDirectMessage.agent_id == agent_id,
        )
        .order_by(MentorDirectMessage.created_at.asc())
        .all()
    )
    history_str = "\n".join(
        f"{'STUDENT' if m.role == 'user' else persona['name'].upper()}: {m.content[:400]}"
        for m in prior_msgs[-8:]
    )

    # Persist user message immediately
    u_row = MentorDirectMessage(
        id=f"dm-{uuid.uuid4().hex[:12]}",
        user_id=user.id,
        exam_track=exam_track,
        agent_id=agent_id,
        role="user",
        content=message.strip(),
        model_used="",
    )
    db.add(u_row)
    db.commit()

    yield {"type": "status", "stage": f"{persona['name']} is checking your study memory & guidelines..."}

    # Pull corroborating Nigerian FMOH/NCDC curriculum snippets if relevant
    rag_state = rag_retrieval_graph.invoke(
        {
            "question": message.strip(),
            "exam_track": exam_track,
            "sub_track": user.active_sub_track,
            "user_id": user.id,
            "include_personal": True,
            "limit": 3,
        }
    )
    clinical_snippets = "\n".join(
        f"[{c['index']}] {c['title']} ({c['authority_label']}): {c['snippet']}"
        for c in rag_state.get("citations", [])
    )

    system_prompt = (
        f"{persona['system_persona']}\n\n"
        f"You are in a private 1-on-1 mentoring chat with {user.full_name} (preparing for {dossier['track_name']} — {dossier['sub_track_name']}).\n"
        "You have full access to her live study dossier, your team's Shared Mentor Board, and verified Nigerian FMOH/NCDC guidelines.\n"
        "Guidelines:\n"
        "- Stay 100% authentic to your unique personality.\n"
        "- Reference her real strengths, weak subjects, or safety traps when helpful so she feels genuinely known and supported.\n"
        "- For clinical facts/doses, stick strictly to Nigerian FMOH/NCDC guidelines.\n"
        "- Format cleanly in Markdown (concise, warm/sharp depending on your persona, actionable)."
    )
    user_prompt = (
        f"Student Live Dossier & Shared Board Memory:\n{json.dumps({k: dossier[k] for k in ('level', 'xp', 'days_left', 'today_questions', 'daily_goal', 'weakest_subjects', 'strongest_subjects', 'unstarted_subjects', 'safety_fails', 'memory_profile', 'recent_board_posts')}, indent=2)}\n\n"
        f"Relevant Nigerian Clinical Guidelines:\n{clinical_snippets or 'None retrieved for this general mentoring turn.'}\n\n"
        f"Recent 1-on-1 Chat History:\n{history_str or '(First message in this 1-on-1 thread)'}\n\n"
        f"STUDENT: {message.strip()}\n\nReply as {persona['name']}:"
    )

    yield {"type": "meta", "agent_id": agent_id, "agent_name": persona["name"], "tier": tier, "model_used": model_name}

    chunks: List[str] = []
    if model_name != "local_rag":
        try:
            for tok in stream_lcel_text(
                system_prompt=system_prompt,
                user_prompt=user_prompt,
                tier=tier,
                model_override=model_name,
            ):
                chunks.append(tok)
                yield {"type": "token", "content": tok}
        except Exception as exc:
            print(f"[MentorDirectChat] Stream fallback ({agent_id}): {exc}")

    if not chunks:
        fallback = (
            f"Hi {user.full_name}! As **{persona['name']}**, I've reviewed your {dossier['track_name']} progress "
            f"(Level {dossier['level']}, {dossier['today_questions']}/{dossier['daily_goal']} Qs today). "
            f"Let's tackle your request step-by-step and keep you growing into an outstanding doctor!"
        )
        chunks.append(fallback)
        model_name = "local_rag"
        yield {"type": "token", "content": fallback}

    full_reply = "".join(chunks).strip()

    # Lightweight memory extraction (uses fast Luna) -> sync meaningful student struggle/goal to Shared Board!
    synced = False
    board_note_summary = ""
    if len(message.strip()) >= 18:
        mem_extract = invoke_lcel_json(
            system_prompt=(
                "Decide whether the student shared a REAL personal study struggle, upcoming exam/ward-round goal, "
                "or clinical misconception worth sharing with her other 2 medical mentors on the Shared Board.\n"
                "Set worth_sharing=false for greetings, meta-questions asking whether a note exists, or when the mentor "
                "replied that no such note/record exists."
            ),
            user_prompt=(
                f"Mentor: {persona['name']}\nStudent said: {message.strip()}\nMentor replied: {full_reply[:400]}\n\n"
                'Return JSON: {"worth_sharing": true/false, "board_note": "1-2 sentence concise update for the other mentors if true", '
                '"tag": "clinical_gap|study_habit|win|student_request", "weakness_note": "", "student_note": ""}'
            ),
            tier="luna",
        )
        if mem_extract and mem_extract.get("worth_sharing") and mem_extract.get("board_note"):
            synced = True
            board_note_summary = str(mem_extract["board_note"]).strip()

    with SessionLocal() as save_db:
        ai_row = MentorDirectMessage(
            id=f"dm-{uuid.uuid4().hex[:12]}",
            user_id=user.id,
            exam_track=exam_track,
            agent_id=agent_id,
            role="assistant",
            content=full_reply,
            model_used=model_name,
            synced_to_board=synced,
        )
        save_db.add(ai_row)

        if synced and board_note_summary:
            bp = MentorBoardPost(
                id=f"bp-{uuid.uuid4().hex[:12]}",
                user_id=user.id,
                exam_track=exam_track,
                thread_id=f"chat-{agent_id}-{uuid.uuid4().hex[:8]}",
                author_id=agent_id,
                post_type="chat_insight",
                tag=str(mem_extract.get("tag", "study_habit")),
                content=f"[From 1-on-1 Chat] {board_note_summary}",
                model_used=model_name,
            )
            save_db.add(bp)
            save_db.commit()
            _update_memory_and_index(
                db=save_db,
                user_id=user.id,
                exam_track=exam_track,
                agent_id=agent_id,
                tag=bp.tag,
                episodic_text=f"1-on-1 with {persona['name']}: {board_note_summary}",
                weaknesses_add=[mem_extract["weakness_note"]] if mem_extract.get("weakness_note") else None,
                student_notes_add=[mem_extract["student_note"]] if mem_extract.get("student_note") else None,
            )
        else:
            save_db.commit()

    yield {
        "type": "done",
        "agent_id": agent_id,
        "model_used": model_name,
        "synced_to_board": synced,
        "board_note": board_note_summary,
    }
