"""
Start handler — приветствие, главное меню
"""

from aiogram import Router, F
from aiogram.types import Message
from aiogram.filters import CommandStart, Command

from keyboards.keyboards import main_menu_kb

router = Router()

WELCOME_TEXT = """
🏋️‍♂️ <b>Добро пожаловать в FitIt!</b>

Твой персональный помощник по фитнесу и правильному питанию.

<b>Что умеет FitIt:</b>
🥗 Совмещает тренировки и диеты в одном месте
📸 Распознаёт еду по фото и считает калории
💪 Хранит упражнения и программы тренировок
📊 Ведёт дневник питания и статистику

<b>Особенность:</b> пользователи сами создают и делятся тренировочными программами и диетами!

Для начала — <b>войди или зарегистрируйся</b> 👇
"""

ABOUT_TEXT = """
ℹ️ <b>О приложении FitIt</b>

<b>FitIt</b> — это платформа, которая объединяет тренировки и питание в одном месте.

В отличие от большинства приложений, которые фокусируются или только на спорте, или только на диетах — мы совмещаем оба направления!

🔑 <b>Ключевые возможности:</b>
• Подсчёт калорий через фото еды (AI)
• Библиотека упражнений с фильтрами
• Программы тренировок от сообщества
• Готовые диеты от пользователей
• Личный дневник питания
• Статистика за день и неделю

📲 Также доступно как веб-приложение!
"""


@router.message(CommandStart())
async def cmd_start(message: Message, is_authenticated: bool):
    name = message.from_user.first_name or "друг"
    text = WELCOME_TEXT

    if is_authenticated:
        text = (
            f"👋 Привет снова, <b>{name}</b>!\n\n"
            f"Ты уже авторизован. Выбери раздел 👇"
        )

    await message.answer(
        text,
        reply_markup=main_menu_kb(is_authenticated=is_authenticated),
    )


@router.message(F.text == "🏠 Главное меню")
async def go_main_menu(message: Message, is_authenticated: bool):
    await message.answer(
        "🏠 <b>Главное меню</b>",
        reply_markup=main_menu_kb(is_authenticated=is_authenticated),
    )


@router.message(F.text == "ℹ️ О приложении")
@router.message(Command("help"))
async def about_app(message: Message, is_authenticated: bool):
    await message.answer(
        ABOUT_TEXT,
        reply_markup=main_menu_kb(is_authenticated=is_authenticated),
    )
