"""
Activity-Gated Background Scheduler (APScheduler) for the 3-Agent Medical Mentorship Council:
  - Tunde (Luna):      Every 1 hour  (when new activity occurred since last run)
  - Prof. Emeka (Sol): Every 3 hours (when new clinical drills occurred since last run)
  - Dr. Ada (Sol):     Every 5 hours (macro strategy check)
  - Council Roundtable: 2× daily at user's morning_time (08:00) & evening_time (20:00)
"""
from datetime import datetime, timedelta, timezone
from typing import Optional

from apscheduler.schedulers.background import BackgroundScheduler

from app.db import (
    ChatSession,
    ExamAttempt,
    MentorDirectMessage,
    MentorScheduleConfig,
    OsceSession,
    SessionLocal,
    User,
)
from app.graphs.cbt_generator_graph import extract_student_weaknesses, generate_adaptive_cbt_questions
from app.graphs.mentor_council_graph import (
    get_or_create_schedule_config,
    run_council_roundtable,
    run_single_agent_checkin,
)

_scheduler: Optional[BackgroundScheduler] = None


def _has_activity_since(db, user_id: str, since: Optional[datetime]) -> bool:
    if since is None:
        return True
    if db.query(ExamAttempt).filter(ExamAttempt.user_id == user_id, ExamAttempt.created_at > since).first():
        return True
    if db.query(OsceSession).filter(OsceSession.user_id == user_id, OsceSession.completed_at > since).first():
        return True
    if db.query(ChatSession).filter(ChatSession.user_id == user_id, ChatSession.updated_at > since).first():
        return True
    if db.query(MentorDirectMessage).filter(MentorDirectMessage.user_id == user_id, MentorDirectMessage.created_at > since).first():
        return True
    return False


def _is_within_time_window(now_local: datetime, hhmm: str, window_minutes: int = 20) -> bool:
    try:
        h, m = [int(x) for x in hhmm.split(":")]
    except Exception:
        return False
    target = now_local.replace(hour=h, minute=m, second=0, microsecond=0)
    diff = abs((now_local - target).total_seconds()) / 60.0
    return diff <= window_minutes


def mentor_scheduler_tick() -> None:
    """Runs every 15 minutes; executes due 1h / 3h / 5h check-ins and 2x daily council roundtables."""
    now_utc = datetime.now(timezone.utc)
    now_local = datetime.now()

    try:
        with SessionLocal() as db:
            users = db.query(User).all()
            for user in users:
                cfg: MentorScheduleConfig = get_or_create_schedule_config(db, user.id)
                if not cfg.auto_enabled:
                    continue

                track = user.active_track or "mdcn"

                # 1. Tunde — every 1 hour (activity-gated)
                if (
                    cfg.last_tunde_at is None
                    or (now_utc - cfg.last_tunde_at) >= timedelta(hours=max(1, cfg.tunde_interval_hours))
                ) and _has_activity_since(db, user.id, cfg.last_tunde_at):
                    try:
                        run_single_agent_checkin(db, user, track, "tunde")
                    except Exception as exc:
                        print(f"[MentorScheduler] Tunde check-in skipped for {user.id}: {exc}")

                # 2. Prof. Emeka — every 3 hours (activity-gated)
                if (
                    cfg.last_emeka_at is None
                    or (now_utc - cfg.last_emeka_at) >= timedelta(hours=max(1, cfg.emeka_interval_hours))
                ) and _has_activity_since(db, user.id, cfg.last_emeka_at):
                    try:
                        run_single_agent_checkin(db, user, track, "emeka")
                    except Exception as exc:
                        print(f"[MentorScheduler] Prof. Emeka check-in skipped for {user.id}: {exc}")

                # 3. Dr. Ada — every 5 hours (activity-gated)
                if (
                    cfg.last_ada_at is None
                    or (now_utc - cfg.last_ada_at) >= timedelta(hours=max(1, cfg.ada_interval_hours))
                ) and _has_activity_since(db, user.id, cfg.last_ada_at):
                    try:
                        run_single_agent_checkin(db, user, track, "ada")
                    except Exception as exc:
                        print(f"[MentorScheduler] Dr. Ada check-in skipped for {user.id}: {exc}")

                # 4. 2x Daily Council Roundtable (Morning & Evening windows, min 6h gap)
                council_ready = cfg.last_council_at is None or (now_utc - cfg.last_council_at) >= timedelta(hours=6)
                if council_ready:
                    label = None
                    if _is_within_time_window(now_local, cfg.morning_time):
                        label = "Morning Briefing"
                    elif _is_within_time_window(now_local, cfg.evening_time):
                        label = "Evening Review"
                    if label:
                        try:
                            run_council_roundtable(db, user, track, session_label=label)
                        except Exception as exc:
                            print(f"[MentorScheduler] Council failed for {user.id}: {exc}")
    except Exception as exc:
        print(f"[MentorScheduler] Tick error: {exc}")


def continuous_cbt_creator_tick() -> None:
    """
    Background Luna Test-Creator Agent (runs every 4 hours when student has new attempts):
    Continuously creates fresh, deduplicated SBA MCQs targeting the student's recent mistakes
    and active level across their current exam track.
    """
    since = datetime.now(timezone.utc) - timedelta(hours=6)
    try:
        with SessionLocal() as db:
            users = db.query(User).all()
            for user in users:
                cfg = get_or_create_schedule_config(db, user.id)
                if not cfg.auto_enabled:
                    continue
                if not _has_activity_since(db, user.id, since):
                    continue
                track = user.active_track or "mdcn"
                weaknesses = extract_student_weaknesses(db, user, track)
                diff = "hard" if len(weaknesses) == 0 else "clinical"
                try:
                    generate_adaptive_cbt_questions(
                        db=db,
                        user=user,
                        exam_track=track,
                        sub_track=user.active_sub_track,
                        difficulty=diff,
                        count=4,
                        focus_weaknesses=weaknesses,
                        include_personal_notes=True,
                        persist=True,
                    )
                except Exception as exc:
                    print(f"[ContinuousCBTCreator] Skipped for {user.id}: {exc}")
    except Exception as exc:
        print(f"[ContinuousCBTCreator] Tick error: {exc}")


def start_mentor_scheduler() -> None:
    global _scheduler
    if _scheduler is not None and _scheduler.running:
        return
    _scheduler = BackgroundScheduler(daemon=True)
    _scheduler.add_job(mentor_scheduler_tick, "interval", minutes=15, id="mentor_council_tick", replace_existing=True)
    _scheduler.add_job(continuous_cbt_creator_tick, "interval", hours=4, id="continuous_cbt_creator", replace_existing=True)
    _scheduler.start()


def stop_mentor_scheduler() -> None:
    global _scheduler
    if _scheduler is not None and _scheduler.running:
        _scheduler.shutdown(wait=False)
        _scheduler = None
