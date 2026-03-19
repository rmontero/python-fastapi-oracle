"""
main.py — FastAPI application entry point.

Start locally:
    uvicorn app.main:app --reload

Run in production on Oracle Cloud (Ampere A1 ARM VM):
    uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 2
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import Base, engine
from app.routers import notes, users


# ---------------------------------------------------------------------------
# Create tables on startup (idempotent — safe to run every boot)
# ---------------------------------------------------------------------------
@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield
    # teardown (if needed) goes here


# ---------------------------------------------------------------------------
# Application
# ---------------------------------------------------------------------------
app = FastAPI(
    title="Oracle Cloud Notes API",
    description="A simple CRUD API built with FastAPI + SQLAlchemy 2 + Oracle Autonomous Database.",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],   # tighten this in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(users.router, prefix="/api/v1")
app.include_router(notes.router, prefix="/api/v1")


@app.get("/health", tags=["ops"])
def health_check():
    return {"status": "ok"}
