# db/crud.py
from datetime import date, timedelta
from sqlalchemy import select
from db.database import SessionLocal
from db.models import User, DailyEntry

def get_session():
    return SessionLocal()

# User helpers
def get_or_create_user(session, tg_id: int) -> User:
    q = select(User).where(User.tg_id == tg_id)
    r = session.execute(q).scalars().first()
    if r:
        return r
    user = User(tg_id=tg_id)
    session.add(user)
    session.commit()
    session.refresh(user)
    return user

# Daily entries
def save_daily_entry(session, user_id: int, date_: date, payload: dict) -> DailyEntry:
    q = select(DailyEntry).where(DailyEntry.user_id == user_id, DailyEntry.date == date_)
    entry = session.execute(q).scalars().first()
    if entry:
        for k, v in payload.items():
            if hasattr(entry, k):
                setattr(entry, k, v)
    else:
        entry = DailyEntry(user_id=user_id, date=date_, **payload)
        session.add(entry)
    session.commit()
    session.refresh(entry)
    return entry

def get_last_n_entries(session, user_id: int, n: int):
    q = select(DailyEntry).where(DailyEntry.user_id == user_id).order_by(DailyEntry.date.desc()).limit(n)
    return list(session.execute(q).scalars().all())

def get_entries_between(session, user_id: int, start_date: date, end_date: date):
    q = select(DailyEntry).where(DailyEntry.user_id == user_id, DailyEntry.date >= start_date, DailyEntry.date <= end_date).order_by(DailyEntry.date)
    return list(session.execute(q).scalars().all())

def get_7_30_stats(session, user_id: int, days: int):
    today = date.today()
    start = today - timedelta(days=days-1)
    entries = get_entries_between(session, user_id, start, today)
    if not entries:
        return {"count": 0}
    keys = ["sleep_hours","outdoor_min","focus_min","caffeine_cup","mood","stress","sport_min","productivity","social_quality","nutrition_quality"]
    stats = {}
    for k in keys:
        vals = [getattr(e, k) for e in entries]
        stats[k] = sum(vals)/len(vals) if vals else None
    stats["count"] = len(entries)
    return stats
