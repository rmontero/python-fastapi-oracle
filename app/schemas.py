"""
schemas.py — Pydantic v2 models for request validation and response serialisation.

Keeping schemas separate from ORM models is deliberate: it lets us expose
only what we want over the API without leaking DB internals.
"""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field


# ---------------------------------------------------------------------------
# User schemas
# ---------------------------------------------------------------------------
class UserCreate(BaseModel):
    username: str = Field(min_length=3, max_length=50, examples=["rob"])
    email: EmailStr


class UserResponse(BaseModel):
    id: int
    username: str
    email: str
    is_active: bool
    created_at: datetime

    # orm_mode (v1) → model_config with from_attributes (v2)
    model_config = ConfigDict(from_attributes=True)


# ---------------------------------------------------------------------------
# Note schemas
# ---------------------------------------------------------------------------
class NoteCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200, examples=["Deploy to Oracle Cloud"])
    content: str | None = Field(default=None, examples=["Remember to open port 8000 in the security list."])
    is_pinned: bool = False


class NoteUpdate(BaseModel):
    title: str | None = Field(default=None, max_length=200)
    content: str | None = None
    is_pinned: bool | None = None


class NoteResponse(BaseModel):
    id: int
    title: str
    content: str | None
    is_pinned: bool
    created_at: datetime
    updated_at: datetime
    owner_id: int

    model_config = ConfigDict(from_attributes=True)


# ---------------------------------------------------------------------------
# Generic wrappers
# ---------------------------------------------------------------------------
class PaginatedNotes(BaseModel):
    total: int
    skip: int
    limit: int
    items: list[NoteResponse]
