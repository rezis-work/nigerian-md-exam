from datetime import datetime, timezone
from typing import Generator
from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    JSON,
    String,
    Text,
    create_engine,
    text,
)
from sqlalchemy.orm import declarative_base, sessionmaker, Session

from app.config import get_settings

settings = get_settings()

db_url = settings.sqlalchemy_database_url
connect_args = {"check_same_thread": False} if db_url.startswith("sqlite") else {}
engine = create_engine(db_url, pool_pre_ping=True, connect_args=connect_args)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class User(Base):
    __tablename__ = "users"

    id = Column(String(64), primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    full_name = Column(String(255), nullable=False)
    hashed_password = Column(String(255), nullable=False)
    active_track = Column(String(32), default="mdcn", nullable=False)
    active_sub_track = Column(String(64), default="mdcn_medical", nullable=False)
    school_or_country = Column(String(255), default="", nullable=True)
    target_exam_date = Column(String(32), default="", nullable=True)
    daily_question_goal = Column(Integer, default=20, nullable=False)
    bio = Column(Text, default="", nullable=True)
    graduation_year = Column(String(16), default="", nullable=True)
    current_level = Column(String(64), default="", nullable=True)
    target_specialty = Column(String(128), default="", nullable=True)
    study_hours_per_day = Column(Float, default=3.0, nullable=False)
    preferred_study_style = Column(String(64), default="balanced", nullable=False)
    avatar_color = Column(String(32), default="emerald", nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow)


class ExamAttempt(Base):
    __tablename__ = "exam_attempts"

    id = Column(String(64), primary_key=True, index=True)
    user_id = Column(String(64), ForeignKey("users.id"), index=True, nullable=False)
    exam_track = Column(String(32), index=True, nullable=False)
    sub_track = Column(String(64), nullable=True)
    mode = Column(String(32), default="cbt", nullable=False)  # cbt | spotter | meq
    total_questions = Column(Integer, default=0)
    correct_count = Column(Integer, default=0)
    score_percent = Column(Float, default=0.0)
    passed = Column(Boolean, default=False)
    duration_seconds = Column(Integer, default=0)
    subject_breakdown = Column(JSON, default=dict)
    details = Column(JSON, default=list)
    created_at = Column(DateTime(timezone=True), default=utcnow)


class OsceSession(Base):
    __tablename__ = "osce_sessions"

    id = Column(String(64), primary_key=True, index=True)
    user_id = Column(String(64), ForeignKey("users.id"), index=True, nullable=False)
    station_id = Column(String(64), index=True, nullable=False)
    exam_track = Column(String(32), index=True, nullable=False)
    station_title = Column(String(255), nullable=False)
    station_type = Column(String(64), nullable=False)
    subject = Column(String(128), nullable=False)
    status = Column(String(32), default="in_progress")  # in_progress | completed
    transcript = Column(JSON, default=list)
    score_percent = Column(Float, nullable=True)
    passed = Column(Boolean, nullable=True)
    critical_safety_failed = Column(Boolean, default=False)
    scorecard = Column(JSON, nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow)
    completed_at = Column(DateTime(timezone=True), nullable=True)


class Flashcard(Base):
    __tablename__ = "flashcards"

    id = Column(String(64), primary_key=True, index=True)
    user_id = Column(String(64), ForeignKey("users.id"), index=True, nullable=False)
    exam_track = Column(String(32), index=True, nullable=False)
    subject = Column(String(128), nullable=False)
    front = Column(Text, nullable=False)
    back = Column(Text, nullable=False)
    citation = Column(String(255), default="")
    ease_level = Column(Integer, default=1)  # 1 (hard) to 5 (mastered)
    review_count = Column(Integer, default=0)
    next_review_at = Column(DateTime(timezone=True), default=utcnow)
    created_at = Column(DateTime(timezone=True), default=utcnow)


class UploadedDocument(Base):
    __tablename__ = "uploaded_documents"

    id = Column(String(64), primary_key=True, index=True)
    owner_id = Column(String(64), index=True, nullable=False)  # "global" or user_id
    title = Column(String(255), nullable=False)
    filename = Column(String(255), nullable=False)
    exam_tracks = Column(JSON, default=list)
    subject = Column(String(128), default="General")
    source_authority = Column(String(64), default="user_upload")
    chunk_count = Column(Integer, default=0)
    created_at = Column(DateTime(timezone=True), default=utcnow)


class ChatSession(Base):
    __tablename__ = "chat_sessions"

    id = Column(String(64), primary_key=True, index=True)
    user_id = Column(String(64), ForeignKey("users.id"), index=True, nullable=False)
    exam_track = Column(String(32), index=True, nullable=False)
    sub_track = Column(String(64), nullable=True)
    title = Column(String(255), nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)


class ChatMessage(Base):
    __tablename__ = "chat_messages"

    id = Column(String(64), primary_key=True, index=True)
    session_id = Column(String(64), ForeignKey("chat_sessions.id", ondelete="CASCADE"), index=True, nullable=False)
    role = Column(String(16), nullable=False)  # "user" | "assistant"
    content = Column(Text, nullable=False)
    model_tier = Column(String(32), nullable=True)  # "sol" | "luna" | "local_rag"
    model_name = Column(String(64), nullable=True)
    citations = Column(JSON, default=list)
    nigeria_alerts = Column(JSON, default=list)
    safety_notes = Column(JSON, default=list)
    follow_ups = Column(JSON, default=list)
    created_at = Column(DateTime(timezone=True), default=utcnow)


class StudentMemoryProfile(Base):
    __tablename__ = "student_memory_profiles"

    id = Column(String(64), primary_key=True, index=True)
    user_id = Column(String(64), ForeignKey("users.id"), index=True, nullable=False)
    exam_track = Column(String(32), index=True, nullable=False)
    strengths = Column(JSON, default=list)
    weaknesses_and_traps = Column(JSON, default=list)
    pinned_goals = Column(JSON, default=list)
    recent_wins = Column(JSON, default=list)
    student_notes = Column(JSON, default=list)
    momentum_state = Column(String(32), default="fresh_starter")
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)


class MentorBoardPost(Base):
    __tablename__ = "mentor_board_posts"

    id = Column(String(64), primary_key=True, index=True)
    user_id = Column(String(64), ForeignKey("users.id"), index=True, nullable=False)
    exam_track = Column(String(32), index=True, nullable=False)
    thread_id = Column(String(64), index=True, nullable=False)
    author_id = Column(String(32), nullable=False)  # "tunde" | "emeka" | "ada" | "student"
    post_type = Column(String(32), default="checkin")  # checkin | council_turn | council_verdict | student_note | chat_insight
    tag = Column(String(32), default="strategy")  # win | clinical_gap | safety_alert | study_habit | strategy | student_request
    content = Column(Text, nullable=False)
    model_used = Column(String(64), default="")
    created_at = Column(DateTime(timezone=True), default=utcnow)


class CouncilBriefing(Base):
    __tablename__ = "council_briefings"

    id = Column(String(64), primary_key=True, index=True)
    user_id = Column(String(64), ForeignKey("users.id"), index=True, nullable=False)
    exam_track = Column(String(32), index=True, nullable=False)
    thread_id = Column(String(64), index=True, nullable=False)
    session_label = Column(String(64), default="Council Briefing")  # Morning Briefing | Evening Review | On-Demand Council
    headline = Column(String(255), nullable=False)
    summary = Column(Text, nullable=False)
    what_went_well = Column(JSON, default=list)
    what_to_fix = Column(JSON, default=list)
    recommended_actions = Column(JSON, default=list)
    is_read = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), default=utcnow)


class MentorDirectMessage(Base):
    __tablename__ = "mentor_direct_messages"

    id = Column(String(64), primary_key=True, index=True)
    user_id = Column(String(64), ForeignKey("users.id"), index=True, nullable=False)
    exam_track = Column(String(32), index=True, nullable=False)
    agent_id = Column(String(32), index=True, nullable=False)  # "ada" | "emeka" | "tunde"
    role = Column(String(16), nullable=False)  # "user" | "assistant"
    content = Column(Text, nullable=False)
    model_used = Column(String(64), default="")
    synced_to_board = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), default=utcnow)


class MentorScheduleConfig(Base):
    __tablename__ = "mentor_schedule_configs"

    user_id = Column(String(64), ForeignKey("users.id"), primary_key=True)
    auto_enabled = Column(Boolean, default=True, nullable=False)
    tunde_interval_hours = Column(Integer, default=1, nullable=False)
    emeka_interval_hours = Column(Integer, default=3, nullable=False)
    ada_interval_hours = Column(Integer, default=5, nullable=False)
    morning_time = Column(String(8), default="08:00", nullable=False)
    evening_time = Column(String(8), default="20:00", nullable=False)
    last_tunde_at = Column(DateTime(timezone=True), nullable=True)
    last_emeka_at = Column(DateTime(timezone=True), nullable=True)
    last_ada_at = Column(DateTime(timezone=True), nullable=True)
    last_council_at = Column(DateTime(timezone=True), nullable=True)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)


class StudentConnection(Base):
    __tablename__ = "student_connections"

    id = Column(String(64), primary_key=True, index=True)
    requester_id = Column(String(64), ForeignKey("users.id"), index=True, nullable=False)
    addressee_id = Column(String(64), ForeignKey("users.id"), index=True, nullable=False)
    status = Column(String(24), default="pending", index=True, nullable=False)  # pending | accepted | declined
    created_at = Column(DateTime(timezone=True), default=utcnow)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)


class StudyGroup(Base):
    __tablename__ = "study_groups"

    id = Column(String(64), primary_key=True, index=True)
    name = Column(String(160), nullable=False)
    description = Column(Text, default="", nullable=True)
    exam_track = Column(String(32), default="mdcn", index=True, nullable=False)
    focus_subject = Column(String(128), default="All Subjects", nullable=False)
    is_public = Column(Boolean, default=True, nullable=False)
    created_by = Column(String(64), ForeignKey("users.id"), index=True, nullable=False)
    active_call_id = Column(String(128), nullable=True)
    active_call_started_by = Column(String(128), nullable=True)
    active_call_started_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow)


class StudyGroupMember(Base):
    __tablename__ = "study_group_members"

    id = Column(String(64), primary_key=True, index=True)
    group_id = Column(String(64), ForeignKey("study_groups.id", ondelete="CASCADE"), index=True, nullable=False)
    user_id = Column(String(64), ForeignKey("users.id"), index=True, nullable=False)
    role = Column(String(24), default="member", nullable=False)  # admin | member
    joined_at = Column(DateTime(timezone=True), default=utcnow)


class CommunityMessage(Base):
    __tablename__ = "community_messages"

    id = Column(String(64), primary_key=True, index=True)
    room_type = Column(String(16), index=True, nullable=False)  # "dm" | "group"
    room_id = Column(String(160), index=True, nullable=False)   # "dm:<u1>:<u2>" or "group:<gid>"
    sender_id = Column(String(64), ForeignKey("users.id"), index=True, nullable=False)
    message_type = Column(String(24), default="text", nullable=False)  # text | call_invite | system
    content = Column(Text, nullable=False)
    metadata_json = Column(JSON, default=dict)
    created_at = Column(DateTime(timezone=True), default=utcnow)


def init_db() -> None:
    Base.metadata.create_all(bind=engine)
    # Safe lightweight schema migrations for existing PostgreSQL / SQLite DBs
    if not settings.database_url.startswith("sqlite"):
        with engine.begin() as conn:
            conn.execute(text("ALTER TABLE users ADD COLUMN IF NOT EXISTS target_exam_date VARCHAR(32) DEFAULT ''"))
            conn.execute(text("ALTER TABLE users ADD COLUMN IF NOT EXISTS daily_question_goal INTEGER DEFAULT 20 NOT NULL"))
            conn.execute(text("ALTER TABLE users ADD COLUMN IF NOT EXISTS bio TEXT DEFAULT ''"))
            conn.execute(text("ALTER TABLE users ADD COLUMN IF NOT EXISTS graduation_year VARCHAR(16) DEFAULT ''"))
            conn.execute(text("ALTER TABLE users ADD COLUMN IF NOT EXISTS current_level VARCHAR(64) DEFAULT ''"))
            conn.execute(text("ALTER TABLE users ADD COLUMN IF NOT EXISTS target_specialty VARCHAR(128) DEFAULT ''"))
            conn.execute(text("ALTER TABLE users ADD COLUMN IF NOT EXISTS study_hours_per_day DOUBLE PRECISION DEFAULT 3.0 NOT NULL"))
            conn.execute(text("ALTER TABLE users ADD COLUMN IF NOT EXISTS preferred_study_style VARCHAR(64) DEFAULT 'balanced' NOT NULL"))
            conn.execute(text("ALTER TABLE users ADD COLUMN IF NOT EXISTS avatar_color VARCHAR(32) DEFAULT 'emerald' NOT NULL"))
    else:
        # SQLite additive migration safety for local test runs
        with engine.begin() as conn:
            existing_cols = {
                row[1] for row in conn.execute(text("PRAGMA table_info(users)")).fetchall()
            }
            sqlite_cols = [
                ("target_exam_date", "VARCHAR(32) DEFAULT ''"),
                ("daily_question_goal", "INTEGER DEFAULT 20 NOT NULL"),
                ("bio", "TEXT DEFAULT ''"),
                ("graduation_year", "VARCHAR(16) DEFAULT ''"),
                ("current_level", "VARCHAR(64) DEFAULT ''"),
                ("target_specialty", "VARCHAR(128) DEFAULT ''"),
                ("study_hours_per_day", "FLOAT DEFAULT 3.0 NOT NULL"),
                ("preferred_study_style", "VARCHAR(64) DEFAULT 'balanced' NOT NULL"),
                ("avatar_color", "VARCHAR(32) DEFAULT 'emerald' NOT NULL"),
            ]
            for col_name, col_def in sqlite_cols:
                if col_name not in existing_cols:
                    conn.execute(text(f"ALTER TABLE users ADD COLUMN {col_name} {col_def}"))


def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
