"""Daily limits on AI questions, so nobody can run up the Claude bill."""
from collections import Counter
from datetime import date, datetime, timezone
from threading import Lock
from typing import Optional

from fastapi import Depends, HTTPException, Request
from sqlalchemy import update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.config import settings
from app.database import get_db
from app.models.chat_usage import ChatUsage

# Per-visitor counts stay in memory only, so visitor addresses are never stored.
# The total for the day is in the database, so it survives restarts.
_lock = Lock()
_visitors: Counter = Counter()
_visitors_day: Optional[date] = None


def _visitor(request: Request) -> str:
    # Railway puts the visitor's address in X-Real-IP.
    return request.headers.get("x-real-ip") or (request.client.host if request.client else "unknown")


def _count_visitor(visitor: str, today: date) -> bool:
    global _visitors_day
    with _lock:
        if _visitors_day != today:
            _visitors.clear()
            _visitors_day = today
        if _visitors[visitor] >= settings.chat_daily_limit_per_visitor:
            return False
        _visitors[visitor] += 1
        return True


def _count_total(db: Session, today: date) -> bool:
    if settings.chat_daily_limit_total < 1:
        return False
    # Check and add in one step, so simultaneous questions cannot slip past the limit.
    add_one = (
        update(ChatUsage)
        .where(ChatUsage.day == today, ChatUsage.questions < settings.chat_daily_limit_total)
        .values(questions=ChatUsage.questions + 1)
    )
    if db.execute(add_one).rowcount == 0:
        try:
            db.add(ChatUsage(day=today, questions=1))  # first question of the day
            db.commit()
            return True
        except IntegrityError:  # today's row exists: full, or just created by someone else
            db.rollback()
            if db.execute(add_one).rowcount == 0:
                db.rollback()
                return False
    db.commit()
    return True


def check_chat_limits(request: Request, db: Session = Depends(get_db)) -> None:
    today = datetime.now(timezone.utc).date()
    if not _count_visitor(_visitor(request), today):
        raise HTTPException(429, "You've reached today's limit for AI questions. Please come back tomorrow.")
    if not _count_total(db, today):
        raise HTTPException(429, "The AI chat has reached its limit for today. Please come back tomorrow.")
