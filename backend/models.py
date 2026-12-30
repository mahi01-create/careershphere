# =============================================================================
# models.py — SQLAlchemy ORM Models for Career Guidance Web Application
# =============================================================================

from sqlalchemy import (
    Column,
    Integer,
    String,
    Float,
    Text,
    DateTime,
    ForeignKey,
    JSON,
)
from sqlalchemy.orm import relationship
from datetime import datetime, timezone
from database import Base


# -----------------------------------------------------------------------------
# 1. Users Table
# -----------------------------------------------------------------------------
class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String(100), nullable=False)
    email = Column(String(255), unique=True, nullable=False, index=True)
    password = Column(String(255), nullable=False)
    stream = Column(String(100), nullable=True)
    interests = Column(Text, nullable=True)
    created_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
    updated_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    # ── Original Relationships ─────────────────────────────────────────────
    test_results = relationship(
        "TestResult",
        back_populates="user",
        cascade="all, delete-orphan",
        lazy="select",
    )

    # ── New Report Relationships ───────────────────────────────────────────
    reports          = relationship("Report",       back_populates="user", cascade="all, delete-orphan")
    quiz_results     = relationship("QuizResult",   back_populates="user", cascade="all, delete-orphan")
    career_searches  = relationship("CareerSearch", back_populates="user", cascade="all, delete-orphan")
    bookmarks        = relationship("Bookmark",     back_populates="user", cascade="all, delete-orphan")

    def __repr__(self) -> str:
        return f"<User id={self.id} name='{self.name}' email='{self.email}'>"


# -----------------------------------------------------------------------------
# 2. Careers Table
# -----------------------------------------------------------------------------
class Career(Base):
    __tablename__ = "careers"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    career_name = Column(String(150), unique=True, nullable=False, index=True)
    description = Column(Text, nullable=True)
    stream = Column(String(100), nullable=False, index=True)

    degrees = relationship(
        "Degree",
        back_populates="career",
        cascade="all, delete-orphan",
        lazy="select",
    )
    test_results = relationship(
        "TestResult",
        back_populates="career",
        lazy="select",
    )

    def __repr__(self) -> str:
        return f"<Career id={self.id} name='{self.career_name}' stream='{self.stream}'>"


# -----------------------------------------------------------------------------
# 3. Degrees Table
# -----------------------------------------------------------------------------
class Degree(Base):
    __tablename__ = "degrees"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    career_id = Column(
        Integer,
        ForeignKey("careers.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    degree_name = Column(String(200), nullable=False)
    duration = Column(String(50), nullable=False)

    career = relationship("Career", back_populates="degrees")

    def __repr__(self) -> str:
        return (
            f"<Degree id={self.id} name='{self.degree_name}' "
            f"duration='{self.duration}' career_id={self.career_id}>"
        )


# -----------------------------------------------------------------------------
# 4. TestResults Table
# -----------------------------------------------------------------------------
class TestResult(Base):
    __tablename__ = "test_results"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id = Column(
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    recommended_career = Column(String(150), nullable=False)
    recommended_career_id = Column(
        Integer,
        ForeignKey("careers.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    score = Column(Float, nullable=False, default=0.0)
    taken_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    user = relationship("User", back_populates="test_results")
    career = relationship(
        "Career",
        back_populates="test_results",
        foreign_keys=[recommended_career_id],
    )

    def __repr__(self) -> str:
        return (
            f"<TestResult id={self.id} user_id={self.user_id} "
            f"career='{self.recommended_career}' score={self.score}>"
        )


# -----------------------------------------------------------------------------
# 5. ContactMessage Table
# -----------------------------------------------------------------------------
class ContactMessage(Base):
    __tablename__ = "contact_messages"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    email = Column(String, nullable=False)
    message = Column(String, nullable=False)


# -----------------------------------------------------------------------------
# 6. Report Table  ← NEW
# -----------------------------------------------------------------------------
class Report(Base):
    __tablename__ = "reports"

    id         = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id    = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    stream     = Column(String(50),  nullable=True)
    confidence = Column(Integer,     nullable=True)
    subject    = Column(String(100), nullable=True)
    interests  = Column(Text,        nullable=True)
    skills     = Column(Text,        nullable=True)
    grade      = Column(String(50),  nullable=True)
    city       = Column(String(100), nullable=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    user = relationship("User", back_populates="reports")

    def __repr__(self) -> str:
        return f"<Report id={self.id} user_id={self.user_id} stream='{self.stream}'>"


# -----------------------------------------------------------------------------
# 7. QuizResult Table  ← NEW
# -----------------------------------------------------------------------------
class QuizResult(Base):
    __tablename__ = "quiz_results"

    id         = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id    = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    stream     = Column(String(50), nullable=False)
    confidence = Column(Integer,    nullable=True)
    answers    = Column(JSON,       nullable=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    user = relationship("User", back_populates="quiz_results")

    def __repr__(self) -> str:
        return f"<QuizResult id={self.id} user_id={self.user_id} stream='{self.stream}'>"


# -----------------------------------------------------------------------------
# 8. CareerSearch Table  ← NEW
# -----------------------------------------------------------------------------
class CareerSearch(Base):
    __tablename__ = "career_searches"

    id          = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id     = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    subject     = Column(String(100), nullable=True)
    career_name = Column(String(200), nullable=True)
    created_at  = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    user = relationship("User", back_populates="career_searches")

    def __repr__(self) -> str:
        return f"<CareerSearch id={self.id} user_id={self.user_id} subject='{self.subject}'>"


# -----------------------------------------------------------------------------
# 9. Bookmark Table  ← NEW
# -----------------------------------------------------------------------------
class Bookmark(Base):
    __tablename__ = "bookmarks"

    id             = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id        = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    degree_name    = Column(String(200), nullable=False)
    duration       = Column(String(50),  nullable=True)
    fee_range      = Column(String(100), nullable=True)
    entrance_exams = Column(String(500), nullable=True)
    created_at     = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    user = relationship("User", back_populates="bookmarks")

    def __repr__(self) -> str:
        return f"<Bookmark id={self.id} user_id={self.user_id} degree='{self.degree_name}'>"