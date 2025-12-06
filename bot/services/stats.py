# bot/services/stats.py
from datetime import date, timedelta
from db.crud import get_7_30_stats

def make_summary(stats: dict, days: int) -> str:
    if not stats or stats.get("count",0)==0:
        return f"Нет данных за последние {days} дней."
    lines = [f"Статистика за последние {days} дней (записей: {stats['count']})"]
    lines.append(f"Средний сон: {stats.get('sleep_hours',0):.1f} ч")
    lines.append(f"Средний фокус: {int(stats.get('focus_min',0))} мин")
    lines.append(f"Средняя продуктивность: {stats.get('productivity',0):.1f}/5")
    lines.append(f"Средняя поддержка/общение: {stats.get('social_quality',0):.1f}/5")
    lines.append(f"Средний стресс: {stats.get('stress',0):.1f}/5")
    return "\n".join(lines)
