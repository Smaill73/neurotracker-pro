# bot/handlers/daily.py
from aiogram import Router, types, F
from aiogram.fsm.context import FSMContext
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, ReplyKeyboardRemove
from datetime import date as dt_date
from db.crud import get_session, get_or_create_user, save_daily_entry
from bot.states.daily import DailyForm
from bot.services.analyzer import compute_scores, derive_insights, default_tips, format_report, entry_to_dict

router = Router()

def kb_yes_no() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text="Да"), KeyboardButton(text="Нет")]],
        resize_keyboard=True, one_time_keyboard=True
    )

def _parse_yes_no(text: str):
    t = (text or "").strip().lower()
    if t in {"да","yes","y","д","true","1"}:
        return True
    if t in {"нет","no","n","н","false","0"}:
        return False
    return None

@router.message(F.text.in_({"/daily","/start_daily"}))
async def cmd_daily(m: types.Message, state: FSMContext):
    await state.clear()
    await m.answer("Начнём. Сколько часов вы спали? (например 7.5)", reply_markup=ReplyKeyboardRemove())
    await state.set_state(DailyForm.sleep_hours)

@router.message(DailyForm.sleep_hours)
async def q_sleep(m: types.Message, state: FSMContext):
    try:
        val = float(m.text.replace(",", "."))
    except Exception:
        return await m.answer("Введите число часов (например 7.5).")
    if not (0.0 <= val <= 24.0):
        return await m.answer("Часы должны быть в диапазоне 0–24.")
    await state.update_data(sleep_hours=val)
    await m.answer("Минут на улице за день? (целое число)", reply_markup=ReplyKeyboardRemove())
    await state.set_state(DailyForm.outdoor_min)

@router.message(DailyForm.outdoor_min)
async def q_outdoor(m: types.Message, state: FSMContext):
    try:
        v = int(m.text)
    except Exception:
        return await m.answer("Введите целое число минут (0–1440).")
    if not (0 <= v <= 1440):
        return await m.answer("Минуты: 0–1440.")
    await state.update_data(outdoor_min=v)
    await m.answer("Минут фокусной работы/учёбы? (целое число)")
    await state.set_state(DailyForm.focus_min)

@router.message(DailyForm.focus_min)
async def q_focus(m: types.Message, state: FSMContext):
    try:
        v = int(m.text)
    except Exception:
        return await m.answer("Введите целое число минут.")
    if not (0 <= v <= 1440):
        return await m.answer("Минуты: 0–1440.")
    await state.update_data(focus_min=v)
    await m.answer("Был экран после 21:00? (Да/Нет)", reply_markup=kb_yes_no())
    await state.set_state(DailyForm.screen_after_21)

@router.message(DailyForm.screen_after_21)
async def q_screen(m: types.Message, state: FSMContext):
    val = _parse_yes_no(m.text)
    if val is None:
        return await m.answer("Ответьте Да или Нет.", reply_markup=kb_yes_no())
    await state.update_data(screen_after_21=val)
    await m.answer("Сколько чашек кофе/энергетиков за день? (0 если не было)", reply_markup=ReplyKeyboardRemove())
    await state.set_state(DailyForm.caffeine_cup)

@router.message(DailyForm.caffeine_cup)
async def q_cup(m: types.Message, state: FSMContext):
    try:
        v = int(m.text)
    except Exception:
        return await m.answer("Введите целое число (0–20).")
    if not (0 <= v <= 20):
        return await m.answer("0–20.")
    await state.update_data(caffeine_cup=v)
    await m.answer("Был кофе/энергетик после 16:00? (Да/Нет)", reply_markup=kb_yes_no())
    await state.set_state(DailyForm.caffeine_after_16)

@router.message(DailyForm.caffeine_after_16)
async def q_cafpm(m: types.Message, state: FSMContext):
    val = _parse_yes_no(m.text)
    if val is None:
        return await m.answer("Ответьте Да или Нет.", reply_markup=kb_yes_no())
    await state.update_data(caffeine_after_16=val)
    await m.answer("Настроение по шкале 1–5?", reply_markup=ReplyKeyboardRemove())
    await state.set_state(DailyForm.mood)

@router.message(DailyForm.mood)
async def q_mood(m: types.Message, state: FSMContext):
    try:
        v = int(m.text)
    except Exception:
        return await m.answer("Введите число 1–5.")
    if not (1 <= v <= 5):
        return await m.answer("Число 1–5.")
    await state.update_data(mood=v)
    await m.answer("Стресс по шкале 1–5?")
    await state.set_state(DailyForm.stress)

@router.message(DailyForm.stress)
async def q_stress(m: types.Message, state: FSMContext):
    try:
        v = int(m.text)
    except Exception:
        return await m.answer("Введите число 1–5.")
    if not (1 <= v <= 5):
        return await m.answer("1–5.")
    await state.update_data(stress=v)
    await m.answer("Минут спорта? (0 если не было)")
    await state.set_state(DailyForm.sport_min)

@router.message(DailyForm.sport_min)
async def q_sport_min(m: types.Message, state: FSMContext):
    try:
        v = int(m.text)
    except Exception:
        return await m.answer("Введите число минут.")
    if not (0 <= v <= 1440):
        return await m.answer("0–1440.")
    await state.update_data(sport_min=v)
    await m.answer("Интенсивность спорта 1–5? (1 — легко, 5 — очень)")
    await state.set_state(DailyForm.sport_intensity)

@router.message(DailyForm.sport_intensity)
async def q_sport_intensity(m: types.Message, state: FSMContext):
    try:
        v = int(m.text)
    except Exception:
        return await m.answer("1–5.")
    if not (1 <= v <= 5):
        return await m.answer("1–5.")
    await state.update_data(sport_intensity=v)
    await m.answer("Качество питания 1–5?")
    await state.set_state(DailyForm.nutrition_quality)

@router.message(DailyForm.nutrition_quality)
async def q_nutrition(m: types.Message, state: FSMContext):
    try:
        v = int(m.text)
    except Exception:
        return await m.answer("1–5.")
    if not (1 <= v <= 5):
        return await m.answer("1–5.")
    await state.update_data(nutrition_quality=v)
    await m.answer("Продуктивность 1–5?")
    await state.set_state(DailyForm.productivity)

@router.message(DailyForm.productivity)
async def q_productivity(m: types.Message, state: FSMContext):
    try:
        v = int(m.text)
    except Exception:
        return await m.answer("1–5.")
    if not (1 <= v <= 5):
        return await m.answer("1–5.")
    await state.update_data(productivity=v)
    await m.answer("Качество общения/поддержки 1–5?")
    await state.set_state(DailyForm.social_quality)

@router.message(DailyForm.social_quality)
async def q_social(m: types.Message, state: FSMContext):
    try:
        v = int(m.text)
    except Exception:
        return await m.answer("1–5.")
    if not (1 <= v <= 5):
        return await m.answer("1–5.")
    await state.update_data(social_quality=v)
    await m.answer("Оставьте заметку (или «-» если нет):", reply_markup=ReplyKeyboardRemove())
    await state.set_state(DailyForm.notes)

@router.message(DailyForm.notes)
async def finish(m: types.Message, state: FSMContext):
    notes = m.text.strip()
    if notes == "-" or notes == "—":
        notes = ""
    data = await state.get_data()
    data["notes"] = notes
    # Save to DB
    with get_session() as s:
        user = get_or_create_user(s, tg_id=m.from_user.id)
        entry = save_daily_entry(s, user_id=user.id, date_=dt_date.today(), payload=data)
        entry_dict = entry_to_dict(entry)
    # analyze
    scores = compute_scores(entry_dict)
    insights = derive_insights(entry_dict, scores)
    tips = default_tips(scores)
    report = format_report(entry_dict, scores, insights, tips)
    # build pretty text
    text_lines = []
    text_lines.append("📊 Анализ вашего дня\n")
    em_map = {"ok":"🟢","warn":"🟡","bad":"🔴"}
    sleep_p = report["scores"]["sleep"]
    burn_p = report["scores"]["burnout"]
    sleep_lvl = report["levels"]["sleep"]
    burn_lvl = report["levels"]["burnout"]
    text_lines.append(f"{em_map[sleep_lvl]} Сон: {sleep_lvl} ({sleep_p:.2f})")
    text_lines.append(f"{em_map[burn_lvl]} Выгорание: {burn_lvl} ({burn_p:.2f})\n")
    if report["insights"]:
        text_lines.append("💡 Инсайты:")
        for i in report["insights"]:
            text_lines.append(f"• {i}")
    text_lines.append("\n📋 Рекомендации:")
    for t in report["tips"]:
        text_lines.append(f"• {t}")
    text_lines.append("\nМаленькие шаги каждый день дают результат ✨")
    await m.answer("\n".join(text_lines))
    await state.clear()
