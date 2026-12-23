from datetime import date, datetime, timedelta, timezone
import uuid
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.auth import get_current_user
from app.db import ChatSession, CouncilBriefing, ExamAttempt, Flashcard, OsceSession, UploadedDocument, User, get_db
from app.graphs.rag_graph import rag_retrieval_graph
from app.services.langchain_components import invoke_lcel_json
from app.services.qdrant_store import qdrant_store
from app.taxonomy import get_track

router = APIRouter(prefix="/api/analytics", tags=["analytics"])

LEVEL_TIERS = [
    (0, "Level 0 • Fresh Starter", 0, 50),
    (1, "Level 1 • Foundation Builder", 50, 150),
    (2, "Level 2 • Clinical Clerk", 150, 350),
    (3, "Level 3 • Ward Registrar", 350, 700),
    (4, "Level 4 • Exam-Ready Doctor", 700, 1200),
]


class CreateFlashcardRequest(BaseModel):
    exam_track: str
    subject: str
    front: str
    back: str
    citation: str = ""


class ReviewFlashcardRequest(BaseModel):
    rating: str  # "again" | "good" | "easy"


class GenerateFlashcardsRequest(BaseModel):
    exam_track: str = "mdcn"
    subject: str = "Internal Medicine"
    topic: str = ""
    count: int = 5


def _compute_student_level(xp: int) -> Dict[str, Any]:
    if xp <= 0:
        return {
            "level": 0,
            "title": "Level 0 • Fresh Starter",
            "short_label": "Level 0",
            "xp": 0,
            "next_level_xp": 50,
            "progress_percent": 0,
            "is_beginner": True,
            "coaching_note": "Starting from 0? Begin with a quick baseline CBT check or ask your AI Tutor to walk you through your first high-yield topic.",
        }
    chosen = LEVEL_TIERS[0]
    for tier in LEVEL_TIERS:
        if xp >= tier[2]:
            chosen = tier
    lvl, title, floor_xp, ceil_xp = chosen
    span = max(1, ceil_xp - floor_xp)
    pct = min(100, round(((xp - floor_xp) / span) * 100))
    return {
        "level": lvl,
        "title": title,
        "short_label": f"Level {lvl}",
        "xp": xp,
        "next_level_xp": ceil_xp,
        "progress_percent": pct,
        "is_beginner": lvl == 0,
        "coaching_note": (
            "Great start! Build steady momentum across every core subject."
            if lvl == 1
            else "Focus on raising weak subjects above the 50% pass mark and keeping OSCE safety at 100%."
            if lvl <= 3
            else "Strong mastery! Keep sharpening speed with full timed mocks and spaced flashcards."
        ),
    }


def _compute_streak_days(timestamps: List[datetime]) -> int:
    if not timestamps:
        return 0
    unique_days = sorted({ts.date() for ts in timestamps if ts}, reverse=True)
    today = datetime.now(timezone.utc).date()
    if unique_days[0] < today - timedelta(days=1):
        return 0
    streak = 1
    for i in range(len(unique_days) - 1):
        if (unique_days[i] - unique_days[i + 1]).days == 1:
            streak += 1
        else:
            break
    return streak


def _default_exam_date_for_track(exam_track: str) -> str:
    today = date.today()
    # Default realistic upcoming exam window (~90 days out) if user hasn't picked one yet
    target = today + timedelta(days=75 if exam_track == "mdcn" else (90 if exam_track == "mbbs" else 110))
    return target.isoformat()


@router.get("/dashboard")
def get_dashboard(
    exam_track: str = Query("mdcn"),
    sub_track: Optional[str] = Query(None),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    track = get_track(exam_track)
    resolved_sub_id = sub_track or user.active_sub_track
    sub_meta = next(
        (s for s in track["sub_tracks"] if s["id"] == resolved_sub_id),
        track["sub_tracks"][0],
    )
    syllabus_subjects: List[str] = list(sub_meta.get("subjects", []))

    attempts = (
        db.query(ExamAttempt)
        .filter(ExamAttempt.user_id == user.id, ExamAttempt.exam_track == exam_track)
        .order_by(ExamAttempt.created_at.desc())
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
        .all()
    )
    chat_sessions_count = (
        db.query(ChatSession)
        .filter(ChatSession.user_id == user.id, ChatSession.exam_track == exam_track)
        .count()
    )
    flashcards = (
        db.query(Flashcard)
        .filter(Flashcard.user_id == user.id, Flashcard.exam_track == exam_track)
        .all()
    )
    uploaded_count = (
        db.query(UploadedDocument)
        .filter(UploadedDocument.owner_id == user.id)
        .count()
    )

    cbt_attempts = [a for a in attempts if a.mode == "cbt"]
    spotter_attempts = [a for a in attempts if a.mode == "spotter"]
    meq_attempts = [a for a in attempts if a.mode == "meq"]

    avg_cbt = round(sum(a.score_percent for a in cbt_attempts) / len(cbt_attempts), 1) if cbt_attempts else 0.0
    avg_osce = round(sum((s.score_percent or 0.0) for s in osce_sessions) / len(osce_sessions), 1) if osce_sessions else 0.0
    osce_safety_rate = (
        round(
            (sum(1 for s in osce_sessions if not s.critical_safety_failed) / len(osce_sessions)) * 100.0,
            1,
        )
        if osce_sessions
        else 100.0
    )

    # Calculate XP & Student Level (starts strictly at 0 for a brand new track/student)
    total_questions_answered = sum(int(a.total_questions or 0) for a in attempts)
    total_correct = sum(int(a.correct_count or 0) for a in attempts)
    total_flashcard_reviews = sum(int(f.review_count or 0) for f in flashcards)
    xp = (
        total_questions_answered * 5
        + total_correct * 5
        + len(osce_sessions) * 35
        + total_flashcard_reviews * 4
        + chat_sessions_count * 10
    )
    student_level = _compute_student_level(xp)

    # Today's Study Plan & Exam Countdown
    today_date = datetime.now(timezone.utc).date()
    today_questions = sum(
        int(a.total_questions or 0)
        for a in attempts
        if a.created_at and a.created_at.date() == today_date
    ) + sum(
        5
        for s in osce_sessions
        if s.completed_at and s.completed_at.date() == today_date
    )
    daily_goal = int(user.daily_question_goal or 20)
    target_date_str = (user.target_exam_date or "").strip() or _default_exam_date_for_track(exam_track)
    try:
        parsed_target = date.fromisoformat(target_date_str)
        days_remaining = max(0, (parsed_target - today_date).days)
    except ValueError:
        target_date_str = _default_exam_date_for_track(exam_track)
        days_remaining = 75

    all_activity_ts = [a.created_at for a in attempts if a.created_at] + [
        s.completed_at for s in osce_sessions if s.completed_at
    ]
    streak_days = _compute_streak_days(all_activity_ts)

    study_plan = {
        "target_exam_date": target_date_str,
        "has_custom_date": bool((user.target_exam_date or "").strip()),
        "days_remaining": days_remaining,
        "daily_question_goal": daily_goal,
        "today_questions": today_questions,
        "today_progress_percent": min(100, round((today_questions / max(daily_goal, 1)) * 100)),
        "streak_days": streak_days,
        "projected_total_questions": days_remaining * daily_goal,
    }

    # Aggregate subject mastery across attempted subjects AND include untouched syllabus subjects (Starting from 0!)
    subj_scores: Dict[str, List[float]] = {}
    for a in attempts:
        for subj, score in (a.subject_breakdown or {}).items():
            subj_scores.setdefault(subj, []).append(float(score))
    for s in osce_sessions:
        if s.score_percent is not None:
            subj_scores.setdefault(s.subject, []).append(float(s.score_percent))

    attempted_list = [
        {
            "subject": subj,
            "average_score": round(sum(vals) / len(vals), 1),
            "attempts": len(vals),
            "status": (
                "Strong"
                if (sum(vals) / len(vals)) >= 65
                else ("Pass Zone" if (sum(vals) / len(vals)) >= 50 else "Needs Focus")
            ),
            "started": True,
        }
        for subj, vals in sorted(subj_scores.items(), key=lambda kv: sum(kv[1]) / len(kv[1]))
    ]
    seen_subjects = {item["subject"] for item in attempted_list}
    unstarted_list = [
        {
            "subject": subj,
            "average_score": 0.0,
            "attempts": 0,
            "status": "Not Started",
            "started": False,
        }
        for subj in syllabus_subjects
        if subj not in seen_subjects
    ]
    subject_mastery = attempted_list + unstarted_list

    # Intelligent Recommended Next Actions (understands Level 0 starters, weak subjects, safety gaps, untested topics)
    recommended_actions: List[Dict[str, Any]] = []

    failed_safety_osce = next((s for s in osce_sessions if s.critical_safety_failed), None)
    weakest_attempted = attempted_list[0] if attempted_list else None
    due_flashcards = sum(
        1 for f in flashcards if (f.next_review_at is None or f.next_review_at <= datetime.now(timezone.utc))
    )

    if not attempts and not osce_sessions:
        first_subj = syllabus_subjects[0] if syllabus_subjects else "Internal Medicine"
        recommended_actions.append(
            {
                "id": "rec-baseline",
                "priority": "high",
                "badge": "Step 1 • Start from Level 0",
                "title": f"Take Your Baseline {track['short_name']} Assessment",
                "description": "Complete a short CBT set so we can map your strengths, spot weak subjects, and build your personalized study focus.",
                "primary_label": "Start Baseline CBT",
                "target_module": "cbt",
                "target_subject": "all",
            }
        )
        recommended_actions.append(
            {
                "id": "rec-tutor-intro",
                "priority": "medium",
                "badge": "Step 2 • Guided Learning",
                "title": f"Learn Core {first_subj} with Your AI Tutor",
                "description": f"New to {sub_meta['name']}? Ask your AI Study Tutor for a beginner-friendly Nigerian exam roadmap in {first_subj}.",
                "primary_label": f"Study {first_subj}",
                "target_module": "copilot",
                "target_subject": first_subj,
                "tutor_prompt": f"I am starting from scratch for {track['name']} ({sub_meta['name']}). Give me a high-yield beginner roadmap for {first_subj} covering the top exam topics and Nigerian guidelines.",
            }
        )
    else:
        if failed_safety_osce and "osce" in track["enabled_modules"]:
            recommended_actions.append(
                {
                    "id": "rec-safety",
                    "priority": "urgent",
                    "badge": "Critical Safety Priority",
                    "title": f"Fix OSCE Safety Gap: {failed_safety_osce.station_title[:42]}",
                    "description": "A critical safety omission causes an automatic station fail in Nigerian exams. Re-run this station and nail the safety checks.",
                    "primary_label": "Retry OSCE Station",
                    "target_module": "osce",
                    "target_subject": failed_safety_osce.subject,
                }
            )

        if weakest_attempted and weakest_attempted["average_score"] < 65:
            subj = weakest_attempted["subject"]
            recommended_actions.append(
                {
                    "id": "rec-weakest",
                    "priority": "high",
                    "badge": "Weakest Subject Focus",
                    "title": f"Boost {subj} (Currently {weakest_attempted['average_score']}%)",
                    "description": f"Your lowest mastery is in {subj}. Run a targeted drill or ask the AI Tutor to explain the exact Nigerian exam traps here.",
                    "primary_label": f"Drill {subj} CBT",
                    "target_module": "cbt",
                    "target_subject": subj,
                    "secondary_label": f"Ask Tutor about {subj}",
                    "secondary_module": "copilot",
                    "tutor_prompt": f"My score in {subj} is {weakest_attempted['average_score']}% for {track['name']}. Teach me the top 5 high-yield {subj} concepts and Nigerian exam traps I must master to pass.",
                }
            )

        if unstarted_list:
            next_subj = unstarted_list[0]["subject"]
            recommended_actions.append(
                {
                    "id": "rec-unstarted",
                    "priority": "medium",
                    "badge": "Untested Syllabus Topic",
                    "title": f"Explore {next_subj} (0% Tested)",
                    "description": f"You haven't practiced {next_subj} yet in {sub_meta['name']}. Start a quick drill to unlock your mastery score.",
                    "primary_label": f"Start {next_subj} Drill",
                    "target_module": "cbt",
                    "target_subject": next_subj,
                    "secondary_label": "Study with Tutor",
                    "secondary_module": "copilot",
                    "tutor_prompt": f"Introduce me to the highest-yield {next_subj} topics tested in {track['name']} ({sub_meta['name']}) in Nigeria.",
                }
            )

        if due_flashcards > 0 and len(recommended_actions) < 3:
            recommended_actions.append(
                {
                    "id": "rec-flashcards",
                    "priority": "low",
                    "badge": "Spaced Repetition",
                    "title": f"Review {due_flashcards} Due Flashcard{'s' if due_flashcards != 1 else ''}",
                    "description": "Lock missed questions into long-term memory before exam day.",
                    "primary_label": "Review Deck",
                    "target_module": "flashcards",
                    "target_subject": "all",
                }
            )

    all_scores = [a.score_percent for a in attempts] + [
        float(s.score_percent) for s in osce_sessions if s.score_percent is not None
    ]
    readiness_score = round(sum(all_scores) / len(all_scores), 1) if all_scores else 0.0

    recent_activity = [
        {
            "id": a.id,
            "mode": a.mode.upper(),
            "score_percent": a.score_percent,
            "passed": a.passed,
            "total_questions": a.total_questions,
            "created_at": a.created_at.isoformat() if a.created_at else None,
        }
        for a in attempts[:8]
    ] + [
        {
            "id": s.id,
            "mode": "OSCE",
            "score_percent": s.score_percent or 0.0,
            "passed": bool(s.passed),
            "total_questions": 1,
            "label": s.station_title,
            "critical_safety_failed": s.critical_safety_failed,
            "created_at": s.completed_at.isoformat() if s.completed_at else None,
        }
        for s in osce_sessions[:5]
    ]
    recent_activity.sort(key=lambda x: x.get("created_at") or "", reverse=True)

    latest_brf = (
        db.query(CouncilBriefing)
        .filter(CouncilBriefing.user_id == user.id, CouncilBriefing.exam_track == exam_track)
        .order_by(CouncilBriefing.created_at.desc())
        .first()
    )
    latest_briefing_out = (
        {
            "id": latest_brf.id,
            "session_label": latest_brf.session_label,
            "headline": latest_brf.headline,
            "summary": latest_brf.summary,
            "what_went_well": latest_brf.what_went_well or [],
            "what_to_fix": latest_brf.what_to_fix or [],
            "recommended_actions": latest_brf.recommended_actions or [],
            "is_read": latest_brf.is_read,
            "created_at": latest_brf.created_at.isoformat() if latest_brf.created_at else None,
        }
        if latest_brf
        else None
    )

    return {
        "exam_track": exam_track,
        "track_name": track["name"],
        "pass_mark": track["pass_mark"],
        "readiness_score": readiness_score,
        "readiness_status": (
            "Starting at Level 0"
            if not all_scores
            else (
                "Exam Ready (≥65%)"
                if readiness_score >= 65
                else ("Passing Zone (≥50%)" if readiness_score >= 50 else "Below 50% Pass Mark")
            )
        ),
        "student_level": student_level,
        "study_plan": study_plan,
        "recommended_actions": recommended_actions[:3],
        "latest_briefing": latest_briefing_out,
        "metrics": {
            "cbt_attempts": len(cbt_attempts),
            "cbt_avg_score": avg_cbt,
            "spotter_attempts": len(spotter_attempts),
            "meq_attempts": len(meq_attempts),
            "osce_completed": len(osce_sessions),
            "osce_avg_score": avg_osce,
            "osce_safety_pass_rate": osce_safety_rate,
            "flashcard_count": len(flashcards),
            "uploaded_docs_count": uploaded_count,
        },
        "subject_mastery": subject_mastery,
        "recent_activity": recent_activity[:10],
        "qdrant_counts": qdrant_store.get_collection_counts(),
    }


@router.get("/flashcards")
def list_flashcards(
    exam_track: Optional[str] = Query(None),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    q = db.query(Flashcard).filter(Flashcard.user_id == user.id)
    if exam_track:
        q = q.filter(Flashcard.exam_track == exam_track)
    cards = q.order_by(Flashcard.next_review_at.asc()).all()
    return {
        "flashcards": [
            {
                "id": c.id,
                "exam_track": c.exam_track,
                "subject": c.subject,
                "front": c.front,
                "back": c.back,
                "citation": c.citation,
                "ease_level": c.ease_level,
                "review_count": c.review_count,
                "next_review_at": c.next_review_at.isoformat() if c.next_review_at else None,
            }
            for c in cards
        ]
    }


@router.post("/flashcards")
def create_flashcard(
    req: CreateFlashcardRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    card = Flashcard(
        id=f"fc-{uuid.uuid4().hex[:12]}",
        user_id=user.id,
        exam_track=req.exam_track,
        subject=req.subject,
        front=req.front.strip(),
        back=req.back.strip(),
        citation=req.citation.strip(),
    )
    db.add(card)
    db.commit()
    db.refresh(card)
    return {
        "id": card.id,
        "exam_track": card.exam_track,
        "subject": card.subject,
        "front": card.front,
        "back": card.back,
        "citation": card.citation,
        "ease_level": card.ease_level,
        "review_count": card.review_count,
    }


@router.post("/flashcards/{card_id}/review")
def review_flashcard(
    card_id: str,
    req: ReviewFlashcardRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    card = db.query(Flashcard).filter(Flashcard.id == card_id, Flashcard.user_id == user.id).first()
    if not card:
        raise HTTPException(status_code=404, detail="Flashcard not found")

    now = datetime.now(timezone.utc)
    card.review_count = (card.review_count or 0) + 1
    if req.rating == "again":
        card.ease_level = 1
        card.next_review_at = now + timedelta(minutes=15)
    elif req.rating == "easy":
        card.ease_level = min(5, (card.ease_level or 1) + 2)
        card.next_review_at = now + timedelta(days=card.ease_level * 2)
    else:  # good
        card.ease_level = min(5, (card.ease_level or 1) + 1)
        card.next_review_at = now + timedelta(days=card.ease_level)

    db.add(card)
    db.commit()
    db.refresh(card)
    return {
        "id": card.id,
        "ease_level": card.ease_level,
        "review_count": card.review_count,
        "next_review_at": card.next_review_at.isoformat(),
    }


@router.delete("/flashcards/{card_id}")
def delete_flashcard(
    card_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    card = db.query(Flashcard).filter(Flashcard.id == card_id, Flashcard.user_id == user.id).first()
    if not card:
        raise HTTPException(status_code=404, detail="Flashcard not found")
    db.delete(card)
    db.commit()
    return {"deleted": True, "id": card_id}


@router.post("/flashcards/generate")
def generate_ai_flashcards(
    req: GenerateFlashcardsRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    count = max(1, min(8, int(req.count or 5)))
    query = f"{req.subject} {req.topic or 'high-yield Nigerian medical exam clinchers doses red flags'}".strip()
    rag_out = rag_retrieval_graph.invoke(
        {
            "question": query,
            "exam_track": req.exam_track,
            "subject": req.subject if req.subject.lower() != "all" else None,
            "user_id": user.id,
            "include_personal": True,
            "limit": 4,
        }
    )
    docs = rag_out.get("ranked_docs", [])
    ctx = "\n---\n".join(
        f"[{d.get('title', 'Clinical Reference')}]: {d.get('content', '')[:900]}"
        for d in docs
    )
    llm_res = invoke_lcel_json(
        system_prompt=(
            "You are a Nigerian medical exam tutor creating concise, high-yield spaced-repetition flashcards. "
            "Use clean Markdown formatting (**bold** for drug doses/key terms and `- ` bullets when listing 2-4 points). "
            "Do NOT use raw markdown `#` heading hashtags on card fronts or backs."
        ),
        user_prompt=(
            f"Exam Track: {req.exam_track} | Subject: {req.subject} | Focus Topic: {req.topic or 'High-yield exam clinchers'}\n"
            f"Create EXACTLY {count} distinct flashcards grounded in this Nigerian clinical material:\n{ctx}\n\n"
            'Return ONLY JSON: {"cards":[{"front":"Crisp clinical prompt/question","back":"Concise high-yield answer with exact doses/bullets","citation":"Source title"}]}'
        ),
        tier="luna",
    )
    raw_cards = list(llm_res.get("cards") or []) if (llm_res and isinstance(llm_res, dict)) else []
    created: List[Dict[str, Any]] = []
    for rc in raw_cards[:count]:
        f_txt = str(rc.get("front") or "").strip()
        b_txt = str(rc.get("back") or "").strip()
        if not f_txt or not b_txt:
            continue
        card = Flashcard(
            id=f"fc-{uuid.uuid4().hex[:12]}",
            user_id=user.id,
            exam_track=req.exam_track,
            subject=req.subject,
            front=f_txt,
            back=b_txt,
            citation=str(rc.get("citation") or "MedPrep NG Study Library").strip(),
        )
        db.add(card)
        created.append(
            {
                "id": card.id,
                "exam_track": card.exam_track,
                "subject": card.subject,
                "front": card.front,
                "back": card.back,
                "citation": card.citation,
                "ease_level": card.ease_level,
                "review_count": card.review_count,
            }
        )
    db.commit()
    return {"created_count": len(created), "flashcards": created}
