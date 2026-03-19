"""
database.py — SQLAlchemy engine wired to Oracle Autonomous Database.

python-oracledb operates in "thin" mode by default (no Oracle Instant Client
required). For ADB (Autonomous Database) the wallet is still needed for TLS,
but we pass wallet_location / wallet_password through connect_args rather than
installing any native library.
"""

import oracledb
from sqlalchemy import create_engine, event
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from app.config import settings

# ---------------------------------------------------------------------------
# Oracle dialect URL — uses the `oracle+oracledb` dialect shipped with
# SQLAlchemy 2.x. Credentials are NOT embedded in the URL so they never
# appear in logs; they are supplied via connect_args instead.
# ---------------------------------------------------------------------------
DATABASE_URL = "oracle+oracledb://:@"

connect_args = {
    "user": settings.oracle_user,
    "password": settings.oracle_password,
    "dsn": settings.oracle_dsn,
    # Wallet is required for mTLS to Oracle ADB (always-free tier).
    # thin-mode supports wallet natively — no Instant Client needed.
    "wallet_location": settings.oracle_wallet_dir,
    "wallet_password": settings.oracle_password,  # usually same as DB password
}

engine = create_engine(
    DATABASE_URL,
    connect_args=connect_args,
    # Oracle ADB free tier allows up to 20 concurrent sessions.
    # Keep the pool small to stay within limits.
    pool_size=5,
    max_overflow=5,
    pool_pre_ping=True,   # recycles stale connections automatically
    echo=settings.app_env == "development",
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


# ---------------------------------------------------------------------------
# Base class for all ORM models
# ---------------------------------------------------------------------------
class Base(DeclarativeBase):
    pass


# ---------------------------------------------------------------------------
# FastAPI dependency — yields a DB session and closes it after the request
# ---------------------------------------------------------------------------
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
