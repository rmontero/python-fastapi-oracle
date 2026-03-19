"""
models.py — SQLAlchemy ORM table definitions.

Oracle naming notes:
  - Table / column names are UPPERCASE by Oracle convention (SQLAlchemy
    normalises this automatically when using the oracle+oracledb dialect).
  - VARCHAR2 is Oracle's preferred variable-length string type.
  - Sequences are used for primary keys instead of AUTOINCREMENT (Oracle
    does not support the MySQL-style AUTO_INCREMENT keyword).
"""

from datetime import datetime, timezone

from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, Sequence, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


# ---------------------------------------------------------------------------
# Users
# ---------------------------------------------------------------------------
user_id_seq = Sequence("user_id_seq")


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(
        Integer, user_id_seq, server_default=user_id_seq.next_value(), primary_key=True
    )
    username: Mapped[str] = mapped_column(String(50), unique=True, nullable=False, index=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )

    # one-to-many: a user owns many notes
    notes: Mapped[list["Note"]] = relationship("Note", back_populates="owner", cascade="all, delete-orphan")

    def __repr__(self) -> str:
        return f"<User id={self.id} username={self.username!r}>"


# ---------------------------------------------------------------------------
# Notes
# ---------------------------------------------------------------------------
note_id_seq = Sequence("note_id_seq")


class Note(Base):
    __tablename__ = "notes"

    id: Mapped[int] = mapped_column(
        Integer, note_id_seq, server_default=note_id_seq.next_value(), primary_key=True
    )
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    content: Mapped[str | None] = mapped_column(Text, nullable=True)
    is_pinned: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    owner_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    owner: Mapped["User"] = relationship("User", back_populates="notes")

    def __repr__(self) -> str:
        return f"<Note id={self.id} title={self.title!r}>"
