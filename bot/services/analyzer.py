# bot/services/analyzer.py
from typing import Dict, Any
from datetime import date, timedelta
from db.crud import get_last_n_entries, get_7_30_stats

def _scale(x, a, b):
    """Clamp and scale x to [0,1] given expected a..b"""
    if x is None:
        return 0.0
    if x <= a:
        return 0.0
    if x >= b:
        return 1.0
    return (x - a) / (b - a)

def compute_scores(entry: dict) -> Dict[str, float]:
    """
    Rule-based scoring producing probabilities 0..1 for:
    - sleep (higher = worse)
    - burnout (higher = worse)
    The design: combine a few signals with weights.
    """
    # sleep risk:
    sleep_hours = entry.get("sleep_hours", 0.0)
    screen_after = 1.0 if entry.get("screen_after_21") else 0.0
    caffeine_after = 1.0 if entry.get("caffeine_after_16") else 0.0
    low_sleep = _scale(7.5 - sleep_hours, 0.0, 5.0)  # if 7.5 or more -> 0, if 2.5 or less -> high
    screen_factor = screen_after * 0.25
    caffeine_factor = caffeine_after * 0.15
    sleep_raw = 0.6 * low_sleep + screen_factor + caffeine_factor
    sleep_score = min(max(sleep_raw, 0.0), 1.0)

    # burnout risk:
    stress = (entry.get("stress", 3) - 1) / 4.0  # 0..1
    mood = (5 - entry.get("mood", 3)) / 4.0  # low mood increases risk
    low_focus = _scale(300 - entry.get("focus_min", 0), 0, 600)  # less focus -> some risk
    social = _scale(3 - entry.get("social_quality", 3), 0, 4)  # low social support increases risk
    burnout_raw = 0.45 * stress + 0.25 * mood + 0.15 * low_focus + 0.15 * social
    burnout_score = min(max(burnout_raw, 0.0), 1.0)

    return {"sleep": round(sleep_score, 4), "burnout": round(burnout_score, 4)}

def derive_insights(entry: dict, scores: dict) -> list[str]:
    insights = []
    sh = entry.get("sleep_hours", 0.0)
    if sh < 6:
        insights.append(f"Накопился дефицит сна ({sh:.1f}ч).")
    elif sh < 7.5:
        insights.append(f"Сон слегка ниже цели ({sh:.1f}ч).")
    if entry.get("screen_after_21"):
        insights.append("Экран поздно вечером влияет на качество сна.")
    if entry.get("caffeine_after_16"):
        insights.append("Кофеин после 16:00 может мешать отдыху.")
    if entry.get("stress", 3) >= 4:
        insights.append("Уровень стресса высокий.")
    if entry.get("mood", 3) <= 2:
        insights.append("Настроение ниже обычного.")
    if entry.get("social_quality", 3) <= 2:
        insights.append("Мало поддержки/общения сегодня.")
    # compare with simple baseline: if high burnout score and low sleep -> combined insight
    if scores.get("burnout", 0) >= 0.6:
        insights.append("Есть признаки накопленного утомления — уделите внимание отдыху и общению.")
    return insights

def default_tips(scores: dict) -> list[str]:
    tips = []
    # universal
    tips.append("Лечь до 23:00 (цель 7.5–8ч).")
    tips.append("Убрать экран за 45 минут до сна.")
    tips.append("Прогулка 10–15 минут завтра.")
    if scores.get("sleep", 0.0) >= 0.5:
        tips.append("Попробуйте днем короткий сон (20–30 минут) при возможности.")
    if scores.get("burnout", 0.25) >= 0.25:
        tips.append("Две короткие паузы по 5–10 минут для дыхания/растяжки.")
        tips.append("Попробуйте поговорить с близким человеком завтра.")
    return tips

def format_report(entry_dict: dict, scores: dict, insights: list[str], tips: list[str]) -> dict:
    # levels: ok/warn/bad
    def lvl(p):
        if p < 0.25:
            return "ok"
        if p < 0.6:
            return "warn"
        return "bad"
    return {
        "scores": scores,
        "levels": {"sleep": lvl(scores["sleep"]), "burnout": lvl(scores["burnout"])},
        "insights": insights,
        "tips": tips
    }

# small helper to create entry dict from SQLAlchemy obj
def entry_to_dict(entry_obj):
    keys = ["sleep_hours","outdoor_min","focus_min","screen_after_21","caffeine_cup","caffeine_after_16","mood","stress","sport_min","sport_intensity","nutrition_quality","productivity","social_quality","notes"]
    d = {k: getattr(entry_obj, k) for k in keys}
    return d
