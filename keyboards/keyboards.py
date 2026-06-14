"""
Клавиатуры FitIt Bot
Красивые кнопки с эмодзи для каждого раздела
"""

from aiogram.types import (
    ReplyKeyboardMarkup,
    KeyboardButton,
    InlineKeyboardMarkup,
    InlineKeyboardButton,
)
from aiogram.utils.keyboard import ReplyKeyboardBuilder, InlineKeyboardBuilder


# ─────────────────────── ГЛАВНОЕ МЕНЮ ───────────────────────

def main_menu_kb(is_authenticated: bool = False) -> ReplyKeyboardMarkup:
    builder = ReplyKeyboardBuilder()
    if is_authenticated:
        builder.row(
            KeyboardButton(text="🏋️ Тренировки"),
            KeyboardButton(text="🥗 Диеты"),
        )
        builder.row(
            KeyboardButton(text="📸 Распознать еду"),
            KeyboardButton(text="📊 Дневник питания"),
        )
        builder.row(
            KeyboardButton(text="💪 Упражнения"),
            KeyboardButton(text="⭐ Избранное"),
        )
        builder.row(
            KeyboardButton(text="👤 Профиль"),
            KeyboardButton(text="🚪 Выйти"),
        )
    else:
        builder.row(
            KeyboardButton(text="🔐 Войти"),
            KeyboardButton(text="📝 Зарегистрироваться"),
        )
        builder.row(KeyboardButton(text="ℹ️ О приложении"))

    return builder.as_markup(
        resize_keyboard=True,
        input_field_placeholder="Выбери раздел 👇",
    )


# ─────────────────────── AUTH ───────────────────────

def cancel_kb() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text="❌ Отмена")]],
        resize_keyboard=True,
    )


def back_to_menu_kb() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text="🏠 Главное меню")]],
        resize_keyboard=True,
    )


# ─────────────────────── ТРЕНИРОВКИ ───────────────────────

def workouts_menu_kb() -> ReplyKeyboardMarkup:
    builder = ReplyKeyboardBuilder()
    builder.row(
        KeyboardButton(text="📋 Все тренировки"),
        KeyboardButton(text="➕ Создать тренировку"),
    )
    builder.row(KeyboardButton(text="🏠 Главное меню"))
    return builder.as_markup(resize_keyboard=True)


def workout_actions_kb(workout_id: int) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(
            text="⭐ В избранное", callback_data=f"fav_workout:{workout_id}"
        )
    )
    builder.row(
        InlineKeyboardButton(
            text="✏️ Редактировать", callback_data=f"edit_workout:{workout_id}"
        ),
        InlineKeyboardButton(
            text="🗑️ Удалить", callback_data=f"del_workout:{workout_id}"
        ),
    )
    builder.row(
        InlineKeyboardButton(text="◀️ Назад", callback_data="workouts_list")
    )
    return builder.as_markup()


def workouts_list_kb(workouts: list, page: int = 0, per_page: int = 5) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    start = page * per_page
    end = start + per_page
    page_items = workouts[start:end]

    for w in page_items:
        name = w.get("name", "Без названия")
        wid = w.get("id")
        builder.row(
            InlineKeyboardButton(
                text=f"🏋️ {name}", callback_data=f"workout:{wid}"
            )
        )

    # Пагинация
    nav_buttons = []
    if page > 0:
        nav_buttons.append(
            InlineKeyboardButton(text="◀️", callback_data=f"workouts_page:{page-1}")
        )
    if end < len(workouts):
        nav_buttons.append(
            InlineKeyboardButton(text="▶️", callback_data=f"workouts_page:{page+1}")
        )
    if nav_buttons:
        builder.row(*nav_buttons)

    builder.row(
        InlineKeyboardButton(text="➕ Создать", callback_data="create_workout")
    )
    return builder.as_markup()


# ─────────────────────── ДИЕТЫ ───────────────────────

def diets_menu_kb() -> ReplyKeyboardMarkup:
    builder = ReplyKeyboardBuilder()
    builder.row(
        KeyboardButton(text="📋 Все диеты"),
        KeyboardButton(text="➕ Создать диету"),
    )
    builder.row(KeyboardButton(text="🏠 Главное меню"))
    return builder.as_markup(resize_keyboard=True)


def diets_list_kb(diets: list, page: int = 0, per_page: int = 5) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    start = page * per_page
    end = start + per_page
    page_items = diets[start:end]

    for d in page_items:
        name = d.get("name", "Без названия")
        did = d.get("id")
        builder.row(
            InlineKeyboardButton(
                text=f"🥗 {name}", callback_data=f"diet:{did}"
            )
        )

    nav_buttons = []
    if page > 0:
        nav_buttons.append(
            InlineKeyboardButton(text="◀️", callback_data=f"diets_page:{page-1}")
        )
    if end < len(diets):
        nav_buttons.append(
            InlineKeyboardButton(text="▶️", callback_data=f"diets_page:{page+1}")
        )
    if nav_buttons:
        builder.row(*nav_buttons)

    builder.row(
        InlineKeyboardButton(text="➕ Создать", callback_data="create_diet")
    )
    return builder.as_markup()


def diet_actions_kb(diet_id: int) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(
            text="⭐ В избранное", callback_data=f"fav_diet:{diet_id}"
        )
    )
    builder.row(
        InlineKeyboardButton(
            text="🗑️ Удалить", callback_data=f"del_diet:{diet_id}"
        ),
        InlineKeyboardButton(text="◀️ Назад", callback_data="diets_list"),
    )
    return builder.as_markup()


# ─────────────────────── УПРАЖНЕНИЯ ───────────────────────

def exercises_menu_kb() -> ReplyKeyboardMarkup:
    builder = ReplyKeyboardBuilder()
    builder.row(
        KeyboardButton(text="📋 Все упражнения"),
        KeyboardButton(text="➕ Добавить упражнение"),
    )
    builder.row(
        KeyboardButton(text="🔍 Поиск по мышцам"),
    )
    builder.row(KeyboardButton(text="🏠 Главное меню"))
    return builder.as_markup(resize_keyboard=True)


def exercises_list_kb(exercises: list, page: int = 0, per_page: int = 5) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    start = page * per_page
    end = start + per_page
    page_items = exercises[start:end]

    for ex in page_items:
        name = ex.get("name", "Без названия")
        eid = ex.get("id")
        builder.row(
            InlineKeyboardButton(
                text=f"💪 {name}", callback_data=f"exercise:{eid}"
            )
        )

    nav_buttons = []
    if page > 0:
        nav_buttons.append(
            InlineKeyboardButton(text="◀️", callback_data=f"exercises_page:{page-1}")
        )
    if end < len(exercises):
        nav_buttons.append(
            InlineKeyboardButton(text="▶️", callback_data=f"exercises_page:{page+1}")
        )
    if nav_buttons:
        builder.row(*nav_buttons)

    return builder.as_markup()


def exercise_actions_kb(exercise_id: int) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(
            text="⭐ В избранное", callback_data=f"fav_exercise:{exercise_id}"
        )
    )
    builder.row(
        InlineKeyboardButton(
            text="🗑️ Удалить", callback_data=f"del_exercise:{exercise_id}"
        ),
        InlineKeyboardButton(text="◀️ Назад", callback_data="exercises_list"),
    )
    return builder.as_markup()


# ─────────────────────── ДНЕВНИК ПИТАНИЯ ───────────────────────

def meals_menu_kb() -> ReplyKeyboardMarkup:
    builder = ReplyKeyboardBuilder()
    builder.row(
        KeyboardButton(text="🍽️ Приёмы сегодня"),
        KeyboardButton(text="🔥 Калории сегодня"),
    )
    builder.row(
        KeyboardButton(text="📈 Калории за неделю"),
        KeyboardButton(text="📸 Сфотографировать еду"),
    )
    builder.row(KeyboardButton(text="🏠 Главное меню"))
    return builder.as_markup(resize_keyboard=True)


def meal_actions_kb(meal_id: int) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(
            text="✏️ Исправить", callback_data=f"edit_meal:{meal_id}"
        ),
        InlineKeyboardButton(
            text="🗑️ Удалить", callback_data=f"del_meal:{meal_id}"
        ),
    )
    return builder.as_markup()


# ─────────────────────── ПРОФИЛЬ ───────────────────────

def profile_kb() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="✏️ Редактировать", callback_data="edit_profile")
    )
    return builder.as_markup()


# ─────────────────────── ИЗБРАННОЕ ───────────────────────

def favorites_list_kb(favorites: list) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for fav in favorites:
        name = fav.get("name") or fav.get("title") or "Без названия"
        fid = fav.get("id")
        builder.row(
            InlineKeyboardButton(
                text=f"⭐ {name}",
                callback_data=f"fav_view:{fid}",
            ),
            InlineKeyboardButton(
                text="🗑️",
                callback_data=f"fav_del:{fid}",
            ),
        )
    return builder.as_markup()


# ─────────────────────── MUSCLE GROUPS ───────────────────────

MUSCLE_GROUPS = [
    ("💪 Бицепс", "biceps"),
    ("🦾 Трицепс", "triceps"),
    ("🏋️ Грудь", "chest"),
    ("🦋 Спина", "back"),
    ("🏃 Ноги", "legs"),
    ("🤸 Плечи", "shoulders"),
    ("🧘 Пресс", "abs"),
    ("🔄 Всё тело", "full_body"),
]


def muscle_groups_kb() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for label, value in MUSCLE_GROUPS:
        builder.button(text=label, callback_data=f"muscle:{value}")
    builder.adjust(2)
    builder.row(
        InlineKeyboardButton(text="◀️ Назад", callback_data="exercises_list_all")
    )
    return builder.as_markup()


# ─────────────────────── CONFIRM ───────────────────────

def confirm_kb(action: str, item_id: int) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(
            text="✅ Да, удалить", callback_data=f"confirm_{action}:{item_id}"
        ),
        InlineKeyboardButton(text="❌ Отмена", callback_data="cancel_action"),
    )
    return builder.as_markup()
