# bot/handlers/report.py
from aiogram import Router, types
from aiogram.filters.command import Command
from db.crud import get_session, get_7_30_stats
from db.models import User
from bot.services.stats import make_summary
from sqlalchemy import select

router = Router()

@router.message(Command("report7"))
async def report7(m: types.Message):
    with get_session() as s:
        q = select(User).where(User.tg_id == m.from_user.id)
        user_obj = s.execute(q).scalars().first()
        if not user_obj:
            return await m.answer("Нет данных — сначала заполните дневник /daily.")
        stats = get_7_30_stats(s, user_obj.id, 7)
    await m.answer(make_summary(stats, 7))

@router.message(Command("report30"))
async def report30(m: types.Message):
    with get_session() as s:
        q = select(User).where(User.tg_id == m.from_user.id)
        user_obj = s.execute(q).scalars().first()
        if not user_obj:
            return await m.answer("Нет данных — сначала заполните дневник /daily.")
        stats = get_7_30_stats(s, user_obj.id, 30)
    await m.answer(make_summary(stats, 30))
