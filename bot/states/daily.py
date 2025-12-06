# bot/states/daily.py
from aiogram.fsm.state import StatesGroup, State

class DailyForm(StatesGroup):
    sleep_hours = State()
    outdoor_min = State()
    focus_min = State()
    screen_after_21 = State()
    caffeine_cup = State()
    caffeine_after_16 = State()
    mood = State()
    stress = State()
    sport_min = State()
    sport_intensity = State()
    nutrition_quality = State()
    productivity = State()
    social_quality = State()
    notes = State()
