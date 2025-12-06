# bot/handlers/common.py
from aiogram import Router, types
from aiogram.filters.command import Command
from aiogram.fsm.context import FSMContext
from bot.handlers.daily import kb_yes_no

router = Router()

@router.message(Command("start"))
async def cmd_start(m: types.Message, state: FSMContext):
    await state.clear()
    await m.answer(
        "Привет! Я — NeuroTracker (локальная версия). Я помогу вести дневник и давать советы.\n"
        "Команды:\n"
        "/daily — заполнить дневник\n"
        "/report7 — отчет за 7 дней\n"
        "/report30 — отчет за 30 дней\n"
        "/help — помощь"
    )

@router.message(Command("help"))
async def cmd_help(m: types.Message):
    await m.answer("Используй /daily чтобы ввести дневник, /report7 и /report30 для отчётов.")
