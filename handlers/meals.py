"""
Meals handler — дневник питания, калории
"""

from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext

from services.auth_api import AuthAPIClient
from keyboards.keyboards import (
    main_menu_kb,
    meals_menu_kb,
    meal_actions_kb,
    cancel_kb,
    confirm_kb,
)
from utils.formatters import (
    auth_required_msg,
    error_msg,
    fmt_calories_summary,
    fmt_weekly_calories,
    success_msg,
)
from utils.states import MealStates

router = Router()


@router.message(F.text == "📊 Дневник питания")
async def meals_section(message: Message, is_authenticated: bool):
    if not is_authenticated:
        await message.answer(auth_required_msg(), reply_markup=main_menu_kb(False))
        return
    await message.answer(
        "📊 <b>Дневник питания</b>\n\nВыбери раздел 👇",
        reply_markup=meals_menu_kb(),
    )


@router.message(F.text == "🍽️ Приёмы сегодня")
async def meals_today(message: Message, token: str, is_authenticated: bool):
    if not is_authenticated:
        await message.answer(auth_required_msg(), reply_markup=main_menu_kb(False))
        return

    result = await AuthAPIClient.get_meals_day(token)

    if result["status"] == 200:
        meals = result["data"]
        if not meals:
            await message.answer(
                "🍽️ <b>Приёмы пищи за сегодня</b>\n\n"
                "Пока пусто! Сфотографируй блюдо — AI посчитает калории 📸",
                reply_markup=meals_menu_kb(),
            )
            return

        await message.answer(
            f"🍽️ <b>Приёмы пищи за сегодня</b> ({len(meals)} шт.)"
        )

        for meal in meals:
            meal_id = meal.get("id")
            total_calories = meal.get("total_calories", 0)
            items = meal.get("items", [])
            created_at = meal.get("created_at", "")

            lines = []
            if created_at:
                lines.append(f"🕐 <b>{str(created_at)[:16]}</b>")

            for item in items:
                name = item.get("name", "—")
                calories = item.get("calories", 0)
                protein = item.get("protein", 0)
                fat = item.get("fat", 0)
                carbs = item.get("carbs", 0)
                lines.append(f"🍽️ <b>{name}</b>")
                lines.append(f"  🔥 {calories} ккал")
                lines.append(f"  🥩 Б: {protein}г  🧈 Ж: {fat}г  🍞 У: {carbs}г")

            lines.append(f"📊 Итого: <b>{total_calories} ккал</b>")
            text = "\n".join(lines)

            await message.answer(
                text,
                reply_markup=meal_actions_kb(meal_id) if meal_id else None,
            )
    else:
        await message.answer(error_msg("Не удалось загрузить дневник."))


@router.message(F.text == "🔥 Калории сегодня")
async def calories_today(message: Message, token: str, is_authenticated: bool):
    if not is_authenticated:
        await message.answer(auth_required_msg(), reply_markup=main_menu_kb(False))
        return

    result = await AuthAPIClient.get_calories_day(token)

    if result["status"] == 200:
        text = fmt_calories_summary(result["data"])
        await message.answer(text, reply_markup=meals_menu_kb())
    else:
        await message.answer(error_msg("Не удалось получить данные."))


@router.message(F.text == "📈 Калории за неделю")
async def calories_week(message: Message, token: str, is_authenticated: bool):
    if not is_authenticated:
        await message.answer(auth_required_msg(), reply_markup=main_menu_kb(False))
        return

    result = await AuthAPIClient.get_calories_week(token)

    if result["status"] == 200:
        text = fmt_weekly_calories(result["data"])
        await message.answer(text, reply_markup=meals_menu_kb())
    else:
        await message.answer(error_msg("Не удалось получить статистику."))


# ────────────── РЕДАКТИРОВАНИЕ БЛЮДА ──────────────

@router.callback_query(F.data.startswith("edit_meal:"))
async def edit_meal_start(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    meal_id = int(callback.data.split(":")[1])
    await state.update_data(editing_meal_id=meal_id)
    await state.set_state(MealStates.editing_field)
    await callback.message.answer(
        "✏️ Введи исправленное <b>название блюда</b>:",
        reply_markup=cancel_kb(),
    )


@router.message(MealStates.editing_field)
async def edit_meal_name(message: Message, state: FSMContext, token: str):
    if message.text == "❌ Отмена":
        await state.clear()
        await message.answer("Отменено.", reply_markup=meals_menu_kb())
        return

    data = await state.get_data()
    meal_id = data.get("editing_meal_id")
    food_name = message.text.strip()

    await state.set_state(None)
    result = await AuthAPIClient.update_meal(token, meal_id, {"food_name": food_name})

    if result["status"] in (200, 204):
        await message.answer(
            success_msg(f"Блюдо обновлено: <b>{food_name}</b>"),
            reply_markup=meals_menu_kb(),
        )
    else:
        await message.answer(
            error_msg("Не удалось обновить запись."),
            reply_markup=meals_menu_kb(),
        )


# ────────────── УДАЛЕНИЕ БЛЮДА ──────────────

@router.callback_query(F.data.startswith("del_meal:"))
async def del_meal_confirm(callback: CallbackQuery):
    await callback.answer()
    meal_id = int(callback.data.split(":")[1])
    await callback.message.answer(
        "🗑️ Удалить эту запись?",
        reply_markup=confirm_kb("meal", meal_id),
    )


@router.callback_query(F.data.startswith("confirm_meal:"))
async def del_meal_execute(callback: CallbackQuery, token: str):
    await callback.answer()
    meal_id = int(callback.data.split(":")[1])

    result = await AuthAPIClient.delete_meal(token, meal_id)
    if result["status"] in (200, 204):
        await callback.message.edit_text(success_msg("Запись удалена."))
    else:
        await callback.message.edit_text(error_msg("Не удалось удалить запись."))


@router.callback_query(F.data == "cancel_action")
async def cancel_action(callback: CallbackQuery):
    await callback.answer("Отменено")
    await callback.message.delete()
