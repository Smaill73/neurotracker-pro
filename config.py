# config.py
import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN", "8277738666:AAH-jwb48QeUHzlzSHivtKA7tBUl5NtOltQ")
DB_PATH = os.getenv("DB_PATH", "sqlite:///./neurotracker.db")
DEFAULT_REMIND_HHMM = os.getenv("DEFAULT_REMIND_HHMM", "22:00")
DEBUG = os.getenv("DEBUG", "1") == "1"

if not BOT_TOKEN:
    print("WARNING: BOT_TOKEN not set in environment. Set BOT_TOKEN before running the bot.")
