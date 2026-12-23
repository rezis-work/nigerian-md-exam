from datetime import date, datetime, timezone
from typing import Any, Dict, List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.auth import (
    create_access_token,
    ensure_demo_user,
    get_current_user,
    hash_password,
    register_user,
    require_authenticated_user,
    verify_password,
)
from app.db import (
    ChatSession,
    ExamAttempt,
    Flashcard,
    OsceSession,
    StudentMemoryProfile,
    UploadedDocument,
    User,
    get_db,
)
from app.taxonomy import TRACKS

router = APIRouter(prefix="/api/auth", tags=["auth"])

VALID_AVATAR_COLORS = {"emerald", "sky", "indigo", "amber", "rose", "teal"}
VALID_STUDY_STYLES = {"balanced", "case_based", "rapid_drill", "deep_concepts"}


class RegisterRequest(BaseModel):
    email: str
    full_name: str
    password: str
    active_track: str = "mdcn"
    active_sub_track: str = "mdcn_medical"
    school_or_country: str = ""


class LoginRequest(BaseModel):
    email: str
    password: str


class UpdateTrackRequest(BaseModel):
    active_track: str
    active_sub_track: Optional[str] = None


class UpdateStudyPlanRequest(BaseModel):
    target_exam_date: Optional[str] = None
    daily_question_goal: Optional[int] = None


class UpdateProfileRequest(BaseModel):
    full_name: Optional[str] = None
    school_or_country: Optional[str] = None
    graduation_year: Optional[str] = None
    current_level: Optional[str] = None
    target_specialty: Optional[str] = None
    bio: Optional[str] = None
    active_track: Optional[str] = None
    active_sub_track: Optional[str] = None
    target_exam_date: Optional[str] = None
    daily_question_goal: Optional[int] = None
    study_hours_per_day: Optional[float] = None
    preferred_study_style: Optional[str] = None
    avatar_color: Optional[str] = None


class ChangePasswordRequest(BaseModel):
    current_password: str
    new_password: str


def _user_dict(user: User) -> dict:
    return {
        "id": user.id,
        "email": user.email,
        "full_name": user.full_name,
        "role": "student",
        "is_demo": user.id == "demo-ng-medstudent",
        "active_track": user.active_track,
        "active_sub_track": user.active_sub_track,
        "school_or_country": user.school_or_country or "",
        "target_exam_date": user.target_exam_date or "",
        "daily_question_goal": int(user.daily_question_goal or 20),
        "bio": user.bio or "",
        "graduation_year": user.graduation_year or "",
        "current_level": user.current_level or "",
        "target_specialty": user.target_specialty or "",
        "study_hours_per_day": float(user.study_hours_per_day or 3.0),
        "preferred_study_style": user.preferred_study_style or "balanced",
        "avatar_color": user.avatar_color or "emerald",
        "created_at": user.created_at.isoformat() if user.created_at else None,
    }


def _compute_readiness_rank(
    total_questions: int,
    avg_accuracy: float,
    osce_passed: int,
    flashcards_total: int,
) -> Dict[str, Any]:
    if total_questions == 0 and osce_passed == 0:
        return {
            "level": 0,
            "title": "Level 0 • Fresh Candidate",
            "next_milestone": "Complete your first CBT drill to establish your baseline",
            "xp": 0,
        }
    xp = (
        total_questions * 10
        + int(avg_accuracy * 5)
        + osce_passed * 120
        + flashcards_total * 15
    )
    if xp >= 3000 and avg_accuracy >= 75 and osce_passed >= 5:
        return {
            "level": 5,
            "title": "Level 5 • Exam Distinction Candidate",
            "next_milestone": "Maintain >=75% accuracy & zero OSCE safety omissions",
            "xp": xp,
        }
    if xp >= 1600 and avg_accuracy >= 65:
        return {
            "level": 4,
            "title": "Level 4 • Registrar-Ready Clinician",
            "next_milestone": "Reach 3,000 XP, >=75% accuracy & 5 OSCE passes",
            "xp": xp,
        }
    if xp >= 800 and avg_accuracy >= 50:
        return {
            "level": 3,
            "title": "Level 3 • Pass-Threshold Contender",
            "next_milestone": "Push overall accuracy above 65% and complete timed OSCEs",
            "xp": xp,
        }
    if xp >= 250:
        return {
            "level": 2,
            "title": "Level 2 • Active Clinical Scholar",
            "next_milestone": "Hit 50%+ overall accuracy and 800 XP to pass exam threshold",
            "xp": xp,
        }
    return {
        "level": 1,
        "title": "Level 1 • Clinical Starter",
        "next_milestone": "Answer 25+ questions to reach Level 2",
        "xp": xp,
    }


def _compute_study_streak(activity_dates: List[date]) -> int:
    if not activity_dates:
        return 0
    unique_days = sorted(set(activity_dates), reverse=True)
    today = datetime.now(timezone.utc).date()
    if (today - unique_days[0]).days > 1:
        return 0
    streak = 1
    for i in range(1, len(unique_days)):
        if (unique_days[i - 1] - unique_days[i]).days == 1:
            streak += 1
        else:
            break
    return streak


@router.post("/register")
def api_register(req: RegisterRequest, db: Session = Depends(get_db)):
    if req.active_track not in TRACKS:
        raise HTTPException(status_code=400, detail="Invalid exam track")
    track = TRACKS[req.active_track]
    valid_subs = {s["id"] for s in track["sub_tracks"]}
    resolved_sub = req.active_sub_track if req.active_sub_track in valid_subs else track["sub_tracks"][0]["id"]
    user = register_user(
        db=db,
        email=req.email,
        full_name=req.full_name,
        password=req.password,
        active_track=req.active_track,
        active_sub_track=resolved_sub,
        school_or_country=req.school_or_country,
    )
    return {"access_token": create_access_token(user.id), "user": _user_dict(user)}


@router.post("/login")
def api_login(req: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == req.email.lower().strip()).first()
    if not user or not verify_password(req.password, user.hashed_password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid email or password")
    return {"access_token": create_access_token(user.id), "user": _user_dict(user)}


@router.post("/demo")
def api_demo_login(db: Session = Depends(get_db)):
    user = ensure_demo_user(db)
    return {"access_token": create_access_token(user.id), "user": _user_dict(user)}


@router.get("/me")
def api_me(user: User = Depends(require_authenticated_user)):
    return _user_dict(user)


@router.get("/profile")
def api_get_profile(
    user: User = Depends(require_authenticated_user),
    db: Session = Depends(get_db),
):
    attempts = (
        db.query(ExamAttempt)
        .filter(ExamAttempt.user_id == user.id)
        .order_by(ExamAttempt.created_at.desc())
        .all()
    )
    osces = (
        db.query(OsceSession)
        .filter(OsceSession.user_id == user.id)
        .order_by(OsceSession.created_at.desc())
        .all()
    )
    flashcards = db.query(Flashcard).filter(Flashcard.user_id == user.id).all()
    docs_count = db.query(UploadedDocument).filter(UploadedDocument.owner_id == user.id).count()
    chat_sessions_count = db.query(ChatSession).filter(ChatSession.user_id == user.id).count()
    memory_profile = (
        db.query(StudentMemoryProfile)
        .filter(
            StudentMemoryProfile.user_id == user.id,
            StudentMemoryProfile.exam_track == user.active_track,
        )
        .first()
    )

    cbt_attempts = [a for a in attempts if a.mode == "cbt"]
    spotter_attempts = [a for a in attempts if a.mode == "spotter"]
    meq_attempts = [a for a in attempts if a.mode == "meq"]

    total_questions = sum(int(a.total_questions or 0) for a in attempts)
    total_correct = sum(int(a.correct_count or 0) for a in attempts)
    overall_accuracy = round((total_correct / total_questions) * 100, 1) if total_questions > 0 else 0.0

    completed_osces = [o for o in osces if o.status == "completed"]
    passed_osces = [o for o in completed_osces if o.passed]
    mastered_flashcards = sum(1 for f in flashcards if int(f.ease_level or 1) >= 4)

    # Aggregate subject mastery across all attempts
    subj_totals: Dict[str, Dict[str, int]] = {}
    for a in attempts:
        bd = a.subject_breakdown or {}
        for subj, counts in bd.items():
            if not isinstance(counts, dict):
                continue
            bucket = subj_totals.setdefault(subj, {"correct": 0, "total": 0})
            bucket["correct"] += int(counts.get("correct", 0))
            bucket["total"] += int(counts.get("total", 0))

    subject_summary = []
    for subj, c in subj_totals.items():
        if c["total"] > 0:
            pct = round((c["correct"] / c["total"]) * 100, 1)
            subject_summary.append({
                "subject": subj,
                "correct": c["correct"],
                "total": c["total"],
                "accuracy_percent": pct,
            })
    subject_summary.sort(key=lambda x: (-x["accuracy_percent"], -x["total"]))

    # Activity dates for streak
    activity_dates: List[date] = []
    for a in attempts:
        if a.created_at:
            activity_dates.append(a.created_at.date())
    for o in osces:
        if o.created_at:
            activity_dates.append(o.created_at.date())
    streak_days = _compute_study_streak(activity_dates)

    # Days until target exam
    days_until_exam: Optional[int] = None
    if user.target_exam_date:
        try:
            target_dt = date.fromisoformat(user.target_exam_date.strip()[:10])
            days_until_exam = (target_dt - datetime.now(timezone.utc).date()).days
        except ValueError:
            days_until_exam = None

    rank = _compute_readiness_rank(
        total_questions=total_questions,
        avg_accuracy=overall_accuracy,
        osce_passed=len(passed_osces),
        flashcards_total=len(flashcards),
    )

    badges = [
        {
            "id": "first_drill",
            "title": "First Clinical Drill",
            "description": "Completed your first CBT, Spotter, or MEQ exam attempt",
            "unlocked": len(attempts) >= 1,
        },
        {
            "id": "pass_mark",
            "title": "MDCN 50% Pass Mark",
            "description": "Achieved >=50% overall accuracy with at least 10 questions",
            "unlocked": total_questions >= 10 and overall_accuracy >= 50.0,
        },
        {
            "id": "osce_safety",
            "title": "OSCE Safety Clinician",
            "description": "Passed at least 1 timed OSCE station with zero safety failures",
            "unlocked": len(passed_osces) >= 1,
        },
        {
            "id": "flashcard_scholar",
            "title": "Active Recall Builder",
            "description": "Built 5 or more spaced-repetition flashcards",
            "unlocked": len(flashcards) >= 5,
        },
        {
            "id": "note_curator",
            "title": "Personal Library Curator",
            "description": "Uploaded personal medical notes or guidelines into your library",
            "unlocked": docs_count >= 1,
        },
        {
            "id": "century_club",
            "title": "100-Question Milestone",
            "description": "Practiced 100+ Nigerian medical exam questions",
            "unlocked": total_questions >= 100,
        },
    ]

    recent_activity = []
    for a in attempts[:8]:
        recent_activity.append({
            "id": a.id,
            "type": a.mode,
            "title": f"{a.mode.upper()} Session ({a.exam_track.upper()})",
            "score_percent": round(float(a.score_percent or 0.0), 1),
            "passed": bool(a.passed),
            "detail": f"{a.correct_count}/{a.total_questions} correct",
            "created_at": a.created_at.isoformat() if a.created_at else None,
        })
    for o in completed_osces[:4]:
        recent_activity.append({
            "id": o.id,
            "type": "osce",
            "title": f"OSCE: {o.station_title}",
            "score_percent": round(float(o.score_percent or 0.0), 1),
            "passed": bool(o.passed),
            "detail": o.subject,
            "created_at": o.completed_at.isoformat() if o.completed_at else (o.created_at.isoformat() if o.created_at else None),
        })
    recent_activity.sort(key=lambda x: x.get("created_at") or "", reverse=True)

    # Profile completeness score (encourages students to personalize for better AI coaching)
    completeness_fields = [
        bool((user.full_name or "").strip()),
        bool((user.school_or_country or "").strip()),
        bool((user.current_level or "").strip()),
        bool((user.target_specialty or "").strip()),
        bool((user.target_exam_date or "").strip()),
        bool((user.bio or "").strip()),
    ]
    profile_completeness = round((sum(completeness_fields) / len(completeness_fields)) * 100)

    return {
        "user": _user_dict(user),
        "profile_completeness": profile_completeness,
        "rank": rank,
        "stats": {
            "total_attempts": len(attempts),
            "cbt_attempts": len(cbt_attempts),
            "spotter_attempts": len(spotter_attempts),
            "meq_attempts": len(meq_attempts),
            "total_questions": total_questions,
            "total_correct": total_correct,
            "overall_accuracy": overall_accuracy,
            "osce_completed": len(completed_osces),
            "osce_passed": len(passed_osces),
            "flashcards_total": len(flashcards),
            "flashcards_mastered": mastered_flashcards,
            "uploaded_notes": docs_count,
            "tutor_sessions": chat_sessions_count,
            "streak_days": streak_days,
            "days_until_exam": days_until_exam,
        },
        "badges": badges,
        "subject_summary": subject_summary,
        "recent_activity": recent_activity[:10],
        "mentor_memory": {
            "momentum_state": memory_profile.momentum_state if memory_profile else "fresh_starter",
            "strengths": (memory_profile.strengths or [])[:5] if memory_profile else [],
            "weaknesses_and_traps": (memory_profile.weaknesses_and_traps or [])[:5] if memory_profile else [],
            "pinned_goals": (memory_profile.pinned_goals or [])[:4] if memory_profile else [],
        },
    }


@router.patch("/profile")
def api_update_profile(
    req: UpdateProfileRequest,
    user: User = Depends(require_authenticated_user),
    db: Session = Depends(get_db),
):
    if req.full_name is not None:
        cleaned = req.full_name.strip()
        if len(cleaned) < 2:
            raise HTTPException(status_code=400, detail="Full name must be at least 2 characters.")
        user.full_name = cleaned
    if req.school_or_country is not None:
        user.school_or_country = req.school_or_country.strip()[:255]
    if req.graduation_year is not None:
        user.graduation_year = req.graduation_year.strip()[:16]
    if req.current_level is not None:
        user.current_level = req.current_level.strip()[:64]
    if req.target_specialty is not None:
        user.target_specialty = req.target_specialty.strip()[:128]
    if req.bio is not None:
        user.bio = req.bio.strip()[:1000]
    if req.target_exam_date is not None:
        user.target_exam_date = req.target_exam_date.strip()[:32]
    if req.daily_question_goal is not None:
        user.daily_question_goal = max(5, min(200, int(req.daily_question_goal)))
    if req.study_hours_per_day is not None:
        user.study_hours_per_day = round(max(0.5, min(16.0, float(req.study_hours_per_day))), 1)
    if req.preferred_study_style is not None:
        style = req.preferred_study_style.strip().lower()
        if style in VALID_STUDY_STYLES:
            user.preferred_study_style = style
    if req.avatar_color is not None:
        color = req.avatar_color.strip().lower()
        if color in VALID_AVATAR_COLORS:
            user.avatar_color = color
    if req.active_track is not None:
        if req.active_track not in TRACKS:
            raise HTTPException(status_code=400, detail="Invalid exam track")
        track = TRACKS[req.active_track]
        valid_subs = {s["id"] for s in track["sub_tracks"]}
        user.active_track = req.active_track
        if req.active_sub_track and req.active_sub_track in valid_subs:
            user.active_sub_track = req.active_sub_track
        elif user.active_sub_track not in valid_subs:
            user.active_sub_track = track["sub_tracks"][0]["id"]
    elif req.active_sub_track is not None:
        track = TRACKS.get(user.active_track)
        if track:
            valid_subs = {s["id"] for s in track["sub_tracks"]}
            if req.active_sub_track in valid_subs:
                user.active_sub_track = req.active_sub_track

    db.add(user)
    db.commit()
    db.refresh(user)
    return _user_dict(user)


@router.post("/change-password")
def api_change_password(
    req: ChangePasswordRequest,
    user: User = Depends(require_authenticated_user),
    db: Session = Depends(get_db),
):
    if not verify_password(req.current_password, user.hashed_password):
        raise HTTPException(status_code=400, detail="Current password is incorrect.")
    if len(req.new_password) < 6:
        raise HTTPException(status_code=400, detail="New password must be at least 6 characters.")
    if req.new_password == req.current_password:
        raise HTTPException(status_code=400, detail="New password must be different from your current password.")
    user.hashed_password = hash_password(req.new_password)
    db.add(user)
    db.commit()
    return {"status": "ok", "message": "Password updated successfully."}


@router.patch("/track")
def api_update_track(
    req: UpdateTrackRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if req.active_track not in TRACKS:
        raise HTTPException(status_code=400, detail="Invalid exam track")
    track = TRACKS[req.active_track]
    default_sub = track["sub_tracks"][0]["id"]
    valid_subs = {s["id"] for s in track["sub_tracks"]}
    user.active_track = req.active_track
    user.active_sub_track = req.active_sub_track if req.active_sub_track in valid_subs else default_sub
    db.add(user)
    db.commit()
    db.refresh(user)
    return _user_dict(user)


@router.patch("/study-plan")
def api_update_study_plan(
    req: UpdateStudyPlanRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if req.target_exam_date is not None:
        user.target_exam_date = req.target_exam_date.strip()
    if req.daily_question_goal is not None:
        user.daily_question_goal = max(5, min(200, int(req.daily_question_goal)))
    db.add(user)
    db.commit()
    db.refresh(user)
    return _user_dict(user)
