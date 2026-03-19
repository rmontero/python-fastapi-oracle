from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app import crud, schemas
from app.database import get_db

router = APIRouter(prefix="/users/{user_id}/notes", tags=["notes"])


def _get_user_or_404(user_id: int, db: Session):
    user = crud.get_user(db, user_id)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found.")
    return user


@router.post("/", response_model=schemas.NoteResponse, status_code=status.HTTP_201_CREATED)
def create_note(
    user_id: int,
    note_in: schemas.NoteCreate,
    db: Session = Depends(get_db),
):
    _get_user_or_404(user_id, db)
    return crud.create_note(db, note_in, owner_id=user_id)


@router.get("/", response_model=schemas.PaginatedNotes)
def list_notes(
    user_id: int,
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    pinned_only: bool = False,
    db: Session = Depends(get_db),
):
    _get_user_or_404(user_id, db)
    items, total = crud.get_notes(db, owner_id=user_id, skip=skip, limit=limit, pinned_only=pinned_only)
    return schemas.PaginatedNotes(total=total, skip=skip, limit=limit, items=items)


@router.get("/{note_id}", response_model=schemas.NoteResponse)
def get_note(user_id: int, note_id: int, db: Session = Depends(get_db)):
    _get_user_or_404(user_id, db)
    note = crud.get_note(db, note_id=note_id, owner_id=user_id)
    if not note:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Note not found.")
    return note


@router.patch("/{note_id}", response_model=schemas.NoteResponse)
def update_note(
    user_id: int,
    note_id: int,
    note_in: schemas.NoteUpdate,
    db: Session = Depends(get_db),
):
    _get_user_or_404(user_id, db)
    note = crud.get_note(db, note_id=note_id, owner_id=user_id)
    if not note:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Note not found.")
    return crud.update_note(db, note, note_in)


@router.delete("/{note_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_note(user_id: int, note_id: int, db: Session = Depends(get_db)):
    _get_user_or_404(user_id, db)
    note = crud.get_note(db, note_id=note_id, owner_id=user_id)
    if not note:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Note not found.")
    crud.delete_note(db, note)
