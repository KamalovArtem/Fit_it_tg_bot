"""
Утилиты для красивого форматирования сообщений бота
"""

from datetime import datetime
from typing import Optional


def fmt_workout(w: dict) -> str:
    name = w.get("name", "—")
    desc = w.get("description", "")
    difficulty = w.get("difficulty", "—")
    duration = w.get("duration_minutes", "—")
    exercises = w.get("exercises", [])

    lines = [
        f"🏋️ <b>{name}</b>",
        "",
        f"📝 <i>{desc}</i>" if desc else "",
        f"⚡ Сложность: <b>{difficulty}</b>",
        f"⏱ Длительность: <b>{duration} мин</b>" if duration != "—" else "",
    ]

    if exercises:
        lines.append("")
        lines.append("💪 <b>Упражнения:</b>")
        for i, ex in enumerate(exercises[:5], 1):
            ex_name = ex.get("name") or ex.get("exercise_name", "—")
            lines.append(f"  {i}. {ex_name}")
        if len(exercises) > 5:
            lines.append(f"  ... и ещё {len(exercises) - 5}")

    return "\n".join(l for l in lines if l is not None)


def fmt_diet(d: dict) -> str:
    name = d.get("name", "—")
    desc = d.get("description", "")
    calories = d.get("calories", d.get("total_calories", "—"))
    protein = d.get("protein", "—")
    fats = d.get("fats", "—")
    carbs = d.get("carbs", "—")
    meals = d.get("meals", [])

    lines = [
        f"🥗 <b>{name}</b>",
        "",
        f"📝 <i>{desc}</i>" if desc else "",
        "",
        "📊 <b>Нутриенты:</b>",
        f"  🔥 Калорий: <b>{calories} ккал</b>",
        f"  🥩 Белки: <b>{protein}г</b>",
        f"  🧈 Жиры: <b>{fats}г</b>",
        f"  🍞 Углеводы: <b>{carbs}г</b>",
    ]

    if meals:
        lines.append("")
        lines.append("🍽️ <b>Приёмы пищи:</b>")
        for i, m in enumerate(meals[:4], 1):
            m_name = m.get("name", "—")
            m_cal = m.get("calories", "")
            lines.append(
                f"  {i}. {m_name}" + (f" — {m_cal} ккал" if m_cal else "")
            )

    return "\n".join(l for l in lines if l is not None)


def fmt_exercise(ex: dict) -> str:
    name = ex.get("name", "—")
    desc = ex.get("description", "")
    muscle = ex.get("muscle_group", ex.get("muscles", "—"))
    difficulty = ex.get("difficulty", "—")
    sets = ex.get("sets", "—")
    reps = ex.get("reps", "—")

    lines = [
        f"💪 <b>{name}</b>",
        "",
        f"📝 <i>{desc}</i>" if desc else "",
        f"🦾 Группа мышц: <b>{muscle}</b>",
        f"⚡ Сложность: <b>{difficulty}</b>",
    ]
    if sets != "—" or reps != "—":
        lines.append(f"🔄 Подходы: <b>{sets}</b> × <b>{reps}</b> повт.")

    return "\n".join(l for l in lines if l is not None)


def fmt_meal(m: dict) -> str:
    food = m.get("food_name", m.get("name", "—"))
    cal = m.get("calories", "—")
    protein = m.get("protein", "—")
    fats = m.get("fats", "—")
    carbs = m.get("carbs", "—")
    weight = m.get("weight_grams", m.get("weight", "—"))
    meal_id = m.get("id", "")

    lines = [
        f"🍽️ <b>{food}</b>",
        f"  🔥 {cal} ккал",
    ]
    if protein != "—":
        lines.append(f"  🥩 Б: {protein}г  🧈 Ж: {fats}г  🍞 У: {carbs}г")
    if weight != "—":
        lines.append(f"  ⚖️ Вес: {weight}г")

    return "\n".join(lines)


def fmt_calories_summary(data: dict) -> str:
    total = data.get("total_calories", data.get("calories", 0))
    date_str = data.get("date", datetime.now().strftime("%Y-%m-%d"))

    return (
        f"📊 <b>Калории за {date_str}</b>\n\n"
        f"🔥 Всего: <b>{total} ккал</b>"
    )


def fmt_weekly_calories(data: dict | list) -> str:
    if isinstance(data, list):
        lines = ["📈 <b>Калории за неделю</b>", ""]
        total = 0
        for day in data:
            date = day.get("date", "—")
            cal = day.get("calories", day.get("total_calories", 0))
            total += cal
            bar = "█" * min(int(cal / 200), 15)
            lines.append(f"📅 {date}: <b>{cal} ккал</b>")
            if bar:
                lines.append(f"  {bar}")
        lines.append("")
        lines.append(f"📊 Итого за неделю: <b>{total} ккал</b>")
        lines.append(f"📉 Среднее в день: <b>{total // 7} ккал</b>")
        return "\n".join(lines)
    else:
        total = data.get("total_calories", data.get("calories", 0))
        return f"📈 <b>Калории за неделю</b>\n\n🔥 Всего: <b>{total} ккал</b>"


def fmt_profile(p: dict) -> str:
    email = p.get("email", "—")
    name = p.get("name", p.get("username", "—"))
    age = p.get("age", "—")
    weight = p.get("weight", "—")
    height = p.get("height", "—")
    goal = p.get("goal", "—")

    bmi = None
    if weight and height and weight != "—" and height != "—":
        try:
            bmi = round(float(weight) / ((float(height) / 100) ** 2), 1)
        except (ValueError, ZeroDivisionError):
            pass

    lines = [
        "👤 <b>Мой профиль</b>",
        "",
        f"📧 Email: <code>{email}</code>",
        f"🏷 Имя: <b>{name}</b>" if name != "—" else "",
        f"🎂 Возраст: <b>{age}</b>" if age != "—" else "",
        "",
        "📐 <b>Параметры:</b>",
        f"  ⚖️ Вес: <b>{weight} кг</b>" if weight != "—" else "  ⚖️ Вес: не указан",
        f"  📏 Рост: <b>{height} см</b>" if height != "—" else "  📏 Рост: не указан",
        f"  📊 ИМТ: <b>{bmi}</b>" if bmi else "",
        f"  🎯 Цель: <b>{goal}</b>" if goal != "—" else "",
    ]

    return "\n".join(l for l in lines if l is not None)


def auth_required_msg() -> str:
    return (
        "🔐 <b>Требуется авторизация</b>\n\n"
        "Для доступа к этому разделу необходимо войти в аккаунт.\n"
        "Нажми 🔐 <b>Войти</b> или 📝 <b>Зарегистрироваться</b>"
    )


def error_msg(detail: str = "") -> str:
    return (
        f"❌ <b>Ошибка</b>\n\n"
        f"{detail or 'Что-то пошло не так. Попробуй позже.'}"
    )


def success_msg(text: str) -> str:
    return f"✅ {text}"
