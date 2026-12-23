from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.auth import (
    create_access_token,
    ensure_demo_user,
    get_current_user,
    register_user,
    require_authenticated_user,
    verify_password,
)
from app.db import User, get_db
from app.taxonomy import TRACKS

router = APIRouter(prefix="/api/auth", tags=["auth"])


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
    }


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
