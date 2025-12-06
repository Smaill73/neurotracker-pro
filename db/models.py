# db/models.py
from datetime import date
import sqlalchemy as sa
from sqlalchemy.orm import Mapped, mapped_column, relationship
from db.database import Base

class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(sa.Integer, primary_key=True, autoincrement=True)
    tg_id: Mapped[int] = mapped_column(sa.BigInteger, unique=True, nullable=False)
    points: Mapped[int] = mapped_column(sa.Integer, default=0, nullable=False)
    streak_current: Mapped[int] = mapped_column(sa.Integer, default=0, nullable=False)
    streak_best: Mapped[int] = mapped_column(sa.Integer, default=0, nullable=False)
    last_entry_date: Mapped[date | None] = mapped_column(sa.Date, nullable=True)

    entries = relationship("DailyEntry", back_populates="user")


class DailyEntry(Base):
    __tablename__ = "daily_entries"
    id: Mapped[int] = mapped_column(sa.Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(sa.ForeignKey("users.id"), nullable=False)
    date: Mapped[date] = mapped_column(sa.Date, nullable=False)
    sleep_hours: Mapped[float] = mapped_column(sa.Float, nullable=False)
    outdoor_min: Mapped[int] = mapped_column(sa.Integer, nullable=False)
    focus_min: Mapped[int] = mapped_column(sa.Integer, nullable=False)
    screen_after_21: Mapped[bool] = mapped_column(sa.Boolean, nullable=False)
    caffeine_cup: Mapped[int] = mapped_column(sa.Integer, nullable=False)
    caffeine_after_16: Mapped[bool] = mapped_column(sa.Boolean, nullable=False)
    mood: Mapped[int] = mapped_column(sa.Integer, nullable=False)  # 1-5
    stress: Mapped[int] = mapped_column(sa.Integer, nullable=False)  # 1-5
    sport_min: Mapped[int] = mapped_column(sa.Integer, nullable=False)
    sport_intensity: Mapped[int] = mapped_column(sa.Integer, nullable=False)  # 1-5
    nutrition_quality: Mapped[int] = mapped_column(sa.Integer, nullable=False)  # 1-5
    productivity: Mapped[int] = mapped_column(sa.Integer, nullable=False)  # 1-5
    social_quality: Mapped[int] = mapped_column(sa.Integer, nullable=False)  # 1-5
    notes: Mapped[str | None] = mapped_column(sa.Text, nullable=True)

    # gamification extras
    sleep_quality: Mapped[int] = mapped_column(sa.Integer, default=0, nullable=False)
    productivity_score: Mapped[int] = mapped_column(sa.Integer, default=0, nullable=False)
    nutrition_score: Mapped[int] = mapped_column(sa.Integer, default=0, nullable=False)

    user = relationship("User", back_populates="entries")
