"""
Photo Food handler — отправка фото, распознавание через Gemini API
"""

from aiogram import Router, F, Bot
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext

from services.auth_api import AuthAPIClient
from keyboards.keyboards import main_menu_kb, cancel_kb, meal_actions_kb
from utils.formatters import auth_required_msg, error_msg, fmt_meal
from utils.states import PhotoFoodStates

router = Router()


@router.message(F.text.in_(["📸 Распознать еду", "📸 Сфотографировать еду"]))
async def start_photo_food(message: Message, state: FSMContext, is_authenticated: bool):
    if not is_authenticated:
        await message.answer(auth_required_msg(), reply_markup=main_menu_kb(False))
        return

    await state.set_state(PhotoFoodStates.waiting_photo)
    await message.answer(
        "📸 <b>Распознавание еды</b>\n\n"
        "Отправь фото блюда — AI определит состав и посчитает калории!\n\n"
        "📌 <i>Советы для лучшего результата:</i>\n"
        "• Сфотографируй блюдо крупным планом\n"
        "• Убедись, что освещение хорошее\n"
        "• Можно несколько блюд на одном фото",
        reply_markup=cancel_kb(),
    )


@router.message(PhotoFoodStates.waiting_photo, F.photo)
async def process_food_photo(message: Message, state: FSMContext, token: str, bot: Bot):
    await state.set_state(None)

    # Берём фото максимального качества
    photo = message.photo[-1]
    file = await bot.get_file(photo.file_id)
    photo_bytes = await bot.download_file(file.file_path)
    photo_data = photo_bytes.read()

    processing_msg = await message.answer(
        "🤖 <b>AI анализирует блюдо...</b>\n\n"
        "⏳ Обычно это занимает 3–10 секунд"
    )

    result = await AuthAPIClient.upload_meal_photo(token, photo_data, "meal.jpg")

    try:
        await processing_msg.delete()
    except Exception:
        pass

    if result["status"] in (200, 201):
        meal_data = result["data"]
        meal_id = meal_data.get("id")

        text = (
            "✅ <b>Еда распознана!</b>\n\n"
            + fmt_meal(meal_data)
            + "\n\n"
            "📝 Запись добавлена в дневник питания"
        )

        kb = meal_actions_kb(meal_id) if meal_id else None
        await message.answer(text, reply_markup=kb)
        await message.answer(
            "Хочешь добавить ещё? Отправь следующее фото или вернись в меню.",
            reply_markup=main_menu_kb(True),
        )
    elif result["status"] == 401:
        await message.answer(
            "🔐 Сессия истекла. Войди заново.",
            reply_markup=main_menu_kb(False),
        )
    else:
        await message.answer(
            "❌ Не удалось распознать блюдо.\n\n"
            "Попробуй другое фото — лучшее освещение или другой угол.",
            reply_markup=main_menu_kb(True),
        )


@router.message(PhotoFoodStates.waiting_photo, ~F.photo)
async def photo_not_sent(message: Message, state: FSMContext):
    if message.text == "❌ Отмена":
        await state.clear()
        await message.answer("Отменено.", reply_markup=main_menu_kb(True))
        return

    await message.answer(
        "📷 Пожалуйста, отправь именно <b>фото</b> блюда."
    )
