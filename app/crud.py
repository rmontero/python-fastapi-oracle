"""
crud.py — All database operations in one place, decoupled from HTTP concerns.

Keeping CRUD separate from route handlers makes the logic easy to test
without spinning up an HTTP server.
"""

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app import models, schemas


# ---------------------------------------------------------------------------
# Users
# ---------------------------------------------------------------------------
def get_user(db: Session, user_id: int) -> models.User | None:
    return db.get(models.User, user_id)


def get_user_by_username(db: Session, username: str) -> models.User | None:
    stmt = select(models.User).where(models.User.username == username)
    return db.scalars(stmt).first()


def get_users(db: Session, skip: int = 0, limit: int = 20) -> list[models.User]:
    stmt = select(models.User).offset(skip).limit(limit)
    return list(db.scalars(stmt).all())


def create_user(db: Session, user_in: schemas.UserCreate) -> models.User:
    db_user = models.User(username=user_in.username, email=user_in.email)
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user


# ---------------------------------------------------------------------------
# Notes
# ---------------------------------------------------------------------------
def get_note(db: Session, note_id: int, owner_id: int) -> models.Note | None:
    stmt = (
        select(models.Note)
        .where(models.Note.id == note_id, models.Note.owner_id == owner_id)
    )
    return db.scalars(stmt).first()


def get_notes(
    db: Session,
    owner_id: int,
    skip: int = 0,
    limit: int = 20,
    pinned_only: bool = False,
) -> tuple[list[models.Note], int]:
    base = select(models.Note).where(models.Note.owner_id == owner_id)
    if pinned_only:
        base = base.where(models.Note.is_pinned.is_(True))

    total = db.scalar(select(func.count()).select_from(base.subquery()))
    items = list(db.scalars(base.order_by(models.Note.updated_at.desc()).offset(skip).limit(limit)).all())
    return items, total or 0


def create_note(db: Session, note_in: schemas.NoteCreate, owner_id: int) -> models.Note:
    db_note = models.Note(**note_in.model_dump(), owner_id=owner_id)
    db.add(db_note)
    db.commit()
    db.refresh(db_note)
    return db_note


def update_note(
    db: Session, db_note: models.Note, note_in: schemas.NoteUpdate
) -> models.Note:
    update_data = note_in.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_note, field, value)
    db.commit()
    db.refresh(db_note)
    return db_note


def delete_note(db: Session, db_note: models.Note) -> None:
    db.delete(db_note)
    db.commit()
