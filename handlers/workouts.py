"""
Workouts handler
"""

from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext

from services.fitness_api import FitnessAPIClient
from keyboards.keyboards import (
    main_menu_kb, workouts_menu_kb, workouts_list_kb,
    workout_actions_kb, cancel_kb, confirm_kb,
)
from utils.formatters import auth_required_msg, error_msg, fmt_workout, success_msg
from utils.states import WorkoutStates

router = Router()


@router.message(F.text == "🏋️ Тренировки")
async def workouts_section(message: Message, is_authenticated: bool):
    if not is_authenticated:
        await message.answer(auth_required_msg(), reply_markup=main_menu_kb(False))
        return
    await message.answer("🏋️ <b>Тренировки</b>\n\nВыбери действие 👇", reply_markup=workouts_menu_kb())


@router.message(F.text == "📋 Все тренировки")
async def list_workouts(message: Message, state: FSMContext, is_authenticated: bool):
    if not is_authenticated:
        await message.answer(auth_required_msg(), reply_markup=main_menu_kb(False))
        return

    await message.answer("⏳ Загружаем тренировки...")
    result = await FitnessAPIClient.get_workouts(limit=100)

    if result["status"] == 200:
        workouts = result["data"]
        if not workouts:
            await message.answer(
                "🏋️ <b>Тренировки</b>\n\nПока нет ни одной. Создай свою! 💪",
                reply_markup=workouts_menu_kb(),
            )
            return
        await state.update_data(workouts_cache=workouts)
        await message.answer(
            f"🏋️ <b>Все тренировки</b> ({len(workouts)} шт.)\n\nВыбери 👇",
            reply_markup=workouts_list_kb(workouts, page=0),
        )
    else:
        await message.answer(error_msg("Не удалось загрузить тренировки."))


@router.callback_query(F.data == "workouts_list")
async def workouts_list_back(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    data = await state.get_data()
    workouts = data.get("workouts_cache", [])
    if not workouts:
        result = await FitnessAPIClient.get_workouts(limit=100)
        workouts = result["data"] if result["status"] == 200 else []
        await state.update_data(workouts_cache=workouts)
    await callback.message.edit_text(
        f"🏋️ <b>Все тренировки</b> ({len(workouts)} шт.)\n\nВыбери 👇",
        reply_markup=workouts_list_kb(workouts, page=0),
    )


@router.callback_query(F.data.startswith("workouts_page:"))
async def workouts_paginate(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    page = int(callback.data.split(":")[1])
    data = await state.get_data()
    workouts = data.get("workouts_cache", [])
    await callback.message.edit_reply_markup(reply_markup=workouts_list_kb(workouts, page=page))


@router.callback_query(F.data.startswith("workout:"))
async def view_workout(callback: CallbackQuery):
    await callback.answer()
    workout_id = int(callback.data.split(":")[1])
    result = await FitnessAPIClient.get_workout(workout_id)
    if result["status"] == 200:
        text = fmt_workout(result["data"])
        await callback.message.answer(text, reply_markup=workout_actions_kb(workout_id))
    else:
        await callback.message.answer(error_msg("Тренировка не найдена."))


# ────────────── СОЗДАНИЕ ──────────────

@router.message(F.text == "➕ Создать тренировку")
@router.callback_query(F.data == "create_workout")
async def create_workout_start(event, state: FSMContext, is_authenticated: bool = True):
    if isinstance(event, CallbackQuery):
        await event.answer()
        msg = event.message
    else:
        msg = event

    if not is_authenticated:
        await msg.answer(auth_required_msg(), reply_markup=main_menu_kb(False))
        return

    await state.set_state(WorkoutStates.waiting_name)
    await msg.answer(
        "➕ <b>Создание тренировки</b>\n\n"
        "Шаг 1/2: Введи <b>название</b>:",
        reply_markup=cancel_kb(),
    )


@router.message(WorkoutStates.waiting_name)
async def workout_name(message: Message, state: FSMContext):
    if message.text == "❌ Отмена":
        await state.clear()
        await message.answer("Отменено.", reply_markup=workouts_menu_kb())
        return
    await state.update_data(w_name=message.text.strip())
    await state.set_state(WorkoutStates.waiting_description)
    await message.answer("Шаг 2/2: Введи <b>описание</b> (или /skip):")


@router.message(WorkoutStates.waiting_description)
async def workout_description(message: Message, state: FSMContext, user_id: int = 0):
    if message.text == "❌ Отмена":
        await state.clear()
        await message.answer("Отменено.", reply_markup=workouts_menu_kb())
        return

    desc = "" if message.text == "/skip" else message.text.strip()
    data = await state.get_data()
    await state.set_state(None)

    payload = {
        "title": data["w_name"],
        "goal_type": desc,
        "description": "",
        "created_by": user_id,
    }

    result = await FitnessAPIClient.create_workout(payload)

    if result["status"] in (200, 201):
        await message.answer(
            f"✅ <b>Тренировка создана!</b>\n\n🏋️ <b>{data['w_name']}</b>",
            reply_markup=workouts_menu_kb(),
        )
    else:
        await message.answer(error_msg("Не удалось создать тренировку."), reply_markup=workouts_menu_kb())


# ────────────── РЕДАКТИРОВАНИЕ ──────────────

@router.callback_query(F.data.startswith("edit_workout:"))
async def edit_workout_start(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    workout_id = int(callback.data.split(":")[1])
    await state.update_data(editing_workout_id=workout_id)
    await state.set_state(WorkoutStates.editing_field)
    await callback.message.answer("✏️ Введи новое <b>название</b>:", reply_markup=cancel_kb())


@router.message(WorkoutStates.editing_field)
async def edit_workout_execute(message: Message, state: FSMContext):
    if message.text == "❌ Отмена":
        await state.clear()
        await message.answer("Отменено.", reply_markup=workouts_menu_kb())
        return
    data = await state.get_data()
    workout_id = data.get("editing_workout_id")
    await state.set_state(None)
    result = await FitnessAPIClient.update_workout(workout_id, {"title": message.text.strip()})
    if result["status"] in (200, 204):
        await message.answer(success_msg("Тренировка обновлена!"), reply_markup=workouts_menu_kb())
    else:
        await message.answer(error_msg("Не удалось обновить."), reply_markup=workouts_menu_kb())


# ────────────── УДАЛЕНИЕ ──────────────

@router.callback_query(F.data.startswith("del_workout:"))
async def del_workout_confirm(callback: CallbackQuery):
    await callback.answer()
    workout_id = int(callback.data.split(":")[1])
    await callback.message.answer("🗑️ Удалить эту тренировку?", reply_markup=confirm_kb("workout", workout_id))


@router.callback_query(F.data.startswith("confirm_workout:"))
async def del_workout_execute(callback: CallbackQuery):
    await callback.answer()
    workout_id = int(callback.data.split(":")[1])
    result = await FitnessAPIClient.delete_workout(workout_id)
    if result["status"] in (200, 204):
        await callback.message.edit_text(success_msg("Тренировка удалена."))
    else:
        await callback.message.edit_text(error_msg("Не удалось удалить."))
