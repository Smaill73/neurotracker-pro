# bot/bot.py
import asyncio
import logging
from aiogram import Bot as AiogramBot, Dispatcher
from aiogram.types import BotCommand
from aiogram.fsm.storage.memory import MemoryStorage
from config import BOT_TOKEN
from db.database import Base, engine
from db import crud
from bot.handlers import common, daily, report
from aiogram import Router

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# create DB if missing
Base.metadata.create_all(engine)

async def main():
    if not BOT_TOKEN:
        print("BOT_TOKEN not set. Aborting.")
        return
    storage = MemoryStorage()
    bot = AiogramBot(token=BOT_TOKEN)
    dp = Dispatcher(storage=storage)
    # include routers (handlers)
    dp.include_router(common.router)
    dp.include_router(daily.router)
    dp.include_router(report.router)

    # set commands
    await bot.set_my_commands([
        BotCommand(command="/daily", description="Ввести дневник"),
        BotCommand(command="/report7", description="Отчёт за 7 дней"),
        BotCommand(command="/report30", description="Отчёт за 30 дней"),
    ])

    print("Bot started. Polling...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("Stopping bot...")
