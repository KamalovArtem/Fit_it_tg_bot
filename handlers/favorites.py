"""
Favorites handler — избранные упражнения, тренировки, диеты
"""

from aiogram import Router, F
from aiogram.types import Message, CallbackQuery

from services.fitness_api import FitnessAPIClient
from keyboards.keyboards import (
    main_menu_kb,
    favorites_list_kb,
    confirm_kb,
)
from utils.formatters import auth_required_msg, error_msg, success_msg

router = Router()


# ────────────── РАЗДЕЛ ──────────────

@router.message(F.text == "⭐ Избранное")
async def favorites_section(message: Message, is_authenticated: bool):
    if not is_authenticated:
        await message.answer(auth_required_msg(), reply_markup=main_menu_kb(False))
        return

    result = await FitnessAPIClient.get_favorites()

    if result["status"] == 200:
        favs = result["data"]
        if not favs:
            await message.answer(
                "⭐ <b>Избранное</b>\n\n"
                "Пока ничего нет.\n\n"
                "Нажми ⭐ <b>В избранное</b> на любой тренировке, "
                "упражнении или диете, чтобы сохранить сюда!",
                reply_markup=main_menu_kb(True),
            )
            return

        await message.answer(
            f"⭐ <b>Избранное</b> ({len(favs)} шт.)",
            reply_markup=favorites_list_kb(favs),
        )
    else:
        await message.answer(error_msg("Не удалось загрузить избранное."))


# ────────────── ДОБАВИТЬ В ИЗБРАННОЕ ──────────────

async def _add_favorite(callback: CallbackQuery, item_type: str, item_id: int):
    payload = {"item_type": item_type, "item_id": item_id}
    result = await FitnessAPIClient.add_favorite(payload)

    if result["status"] in (200, 201):
        await callback.answer("⭐ Добавлено в избранное!", show_alert=True)
    elif result["status"] == 409:
        await callback.answer("Уже в избранном.", show_alert=True)
    else:
        await callback.answer("❌ Не удалось добавить.", show_alert=True)


@router.callback_query(F.data.startswith("fav_workout:"))
async def add_fav_workout(callback: CallbackQuery):
    workout_id = int(callback.data.split(":")[1])
    await _add_favorite(callback, "workout", workout_id)


@router.callback_query(F.data.startswith("fav_exercise:"))
async def add_fav_exercise(callback: CallbackQuery):
    exercise_id = int(callback.data.split(":")[1])
    await _add_favorite(callback, "exercise", exercise_id)


@router.callback_query(F.data.startswith("fav_diet:"))
async def add_fav_diet(callback: CallbackQuery):
    diet_id = int(callback.data.split(":")[1])
    await _add_favorite(callback, "diet", diet_id)


# ────────────── УДАЛИТЬ ИЗ ИЗБРАННОГО ──────────────

@router.callback_query(F.data.startswith("fav_del:"))
async def del_favorite_confirm(callback: CallbackQuery):
    await callback.answer()
    fav_id = int(callback.data.split(":")[1])
    await callback.message.answer(
        "🗑️ Удалить из избранного?",
        reply_markup=confirm_kb("fav", fav_id),
    )


@router.callback_query(F.data.startswith("confirm_fav:"))
async def del_favorite_execute(callback: CallbackQuery):
    await callback.answer()
    fav_id = int(callback.data.split(":")[1])
    result = await FitnessAPIClient.delete_favorite(fav_id)
    if result["status"] in (200, 204):
        await callback.message.edit_text(success_msg("Удалено из избранного."))
    else:
        await callback.message.edit_text(error_msg("Не удалось удалить."))
