"""
Workouts handler — просмотр, создание, удаление тренировок
"""

from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext

from services.fitness_api import FitnessAPIClient
from keyboards.keyboards import (
    main_menu_kb,
    workouts_menu_kb,
    workouts_list_kb,
    workout_actions_kb,
    cancel_kb,
    confirm_kb,
)
from utils.formatters import (
    auth_required_msg,
    error_msg,
    fmt_workout,
    success_msg,
)
from utils.states import WorkoutStates

router = Router()

DIFFICULTY_OPTIONS = ["Лёгкая", "Средняя", "Тяжёлая"]


# ────────────── РАЗДЕЛ ТРЕНИРОВОК ──────────────

@router.message(F.text == "🏋️ Тренировки")
async def workouts_section(message: Message, is_authenticated: bool):
    if not is_authenticated:
        await message.answer(auth_required_msg(), reply_markup=main_menu_kb(False))
        return
    await message.answer(
        "🏋️ <b>Тренировки</b>\n\nВыбери действие 👇",
        reply_markup=workouts_menu_kb(),
    )


# ────────────── СПИСОК ТРЕНИРОВОК ──────────────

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
                "🏋️ <b>Тренировки</b>\n\nПока нет ни одной тренировки.\n"
                "Будь первым — создай свою! 💪",
                reply_markup=workouts_menu_kb(),
            )
            return

        await state.update_data(workouts_cache=workouts)
        await message.answer(
            f"🏋️ <b>Все тренировки</b> ({len(workouts)} шт.)\n\nВыбери тренировку 👇",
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
        f"🏋️ <b>Все тренировки</b> ({len(workouts)} шт.)\n\nВыбери тренировку 👇",
        reply_markup=workouts_list_kb(workouts, page=0),
    )


@router.callback_query(F.data.startswith("workouts_page:"))
async def workouts_paginate(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    page = int(callback.data.split(":")[1])
    data = await state.get_data()
    workouts = data.get("workouts_cache", [])
    await callback.message.edit_reply_markup(
        reply_markup=workouts_list_kb(workouts, page=page)
    )


# ────────────── ПРОСМОТР ТРЕНИРОВКИ ──────────────

@router.callback_query(F.data.startswith("workout:"))
async def view_workout(callback: CallbackQuery):
    await callback.answer()
    workout_id = int(callback.data.split(":")[1])
    result = await FitnessAPIClient.get_workout(workout_id)

    if result["status"] == 200:
        text = fmt_workout(result["data"])
        await callback.message.answer(
            text,
            reply_markup=workout_actions_kb(workout_id),
        )
    else:
        await callback.message.answer(error_msg("Тренировка не найдена."))


# ────────────── СОЗДАНИЕ ТРЕНИРОВКИ ──────────────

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
        "Шаг 1/4: Введи <b>название</b> тренировки:",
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
    await message.answer("Шаг 2/4: Введи <b>описание</b> (или /skip):")


@router.message(WorkoutStates.waiting_description)
async def workout_description(message: Message, state: FSMContext):
    if message.text == "❌ Отмена":
        await state.clear()
        await message.answer("Отменено.", reply_markup=workouts_menu_kb())
        return
    desc = "" if message.text == "/skip" else message.text.strip()
    await state.update_data(w_desc=desc)
    await state.set_state(WorkoutStates.waiting_difficulty)
    await message.answer(
        "Шаг 3/4: Выбери <b>уровень сложности</b>:\n"
        "• <code>Лёгкая</code>\n"
        "• <code>Средняя</code>\n"
        "• <code>Тяжёлая</code>"
    )


@router.message(WorkoutStates.waiting_difficulty)
async def workout_difficulty(message: Message, state: FSMContext):
    if message.text == "❌ Отмена":
        await state.clear()
        await message.answer("Отменено.", reply_markup=workouts_menu_kb())
        return
    difficulty = message.text.strip()
    if difficulty not in DIFFICULTY_OPTIONS:
        await message.answer(
            f"❌ Выбери из вариантов: {', '.join(DIFFICULTY_OPTIONS)}"
        )
        return
    await state.update_data(w_difficulty=difficulty)
    await state.set_state(WorkoutStates.waiting_duration)
    await message.answer("Шаг 4/4: Введи <b>длительность</b> в минутах (или /skip):")


@router.message(WorkoutStates.waiting_duration)
async def workout_duration(message: Message, state: FSMContext):
    if message.text == "❌ Отмена":
        await state.clear()
        await message.answer("Отменено.", reply_markup=workouts_menu_kb())
        return

    duration = None
    if message.text != "/skip":
        try:
            duration = int(message.text.strip())
            if not 1 <= duration <= 600:
                await message.answer("❌ Введи число от 1 до 600 минут:")
                return
        except ValueError:
            await message.answer("❌ Введи целое число минут:")
            return

    data = await state.get_data()
    await state.set_state(None)

    payload = {
        "name": data["w_name"],
        "description": data.get("w_desc", ""),
        "difficulty": data["w_difficulty"],
    }
    if duration is not None:
        payload["duration_minutes"] = duration

    result = await FitnessAPIClient.create_workout(payload)

    if result["status"] in (200, 201):
        w = result["data"]
        await message.answer(
            f"✅ <b>Тренировка создана!</b>\n\n"
            f"🏋️ <b>{w.get('name', data['w_name'])}</b>\n"
            f"⚡ Сложность: {data['w_difficulty']}",
            reply_markup=workouts_menu_kb(),
        )
    else:
        await message.answer(
            error_msg("Не удалось создать тренировку."),
            reply_markup=workouts_menu_kb(),
        )


# ────────────── РЕДАКТИРОВАНИЕ ТРЕНИРОВКИ ──────────────

@router.callback_query(F.data.startswith("edit_workout:"))
async def edit_workout_start(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    workout_id = int(callback.data.split(":")[1])
    await state.update_data(editing_workout_id=workout_id)
    await state.set_state(WorkoutStates.editing_field)
    await callback.message.answer(
        "✏️ Введи новое <b>название</b> для тренировки:",
        reply_markup=cancel_kb(),
    )


@router.message(WorkoutStates.editing_field)
async def edit_workout_execute(message: Message, state: FSMContext):
    if message.text == "❌ Отмена":
        await state.clear()
        await message.answer("Отменено.", reply_markup=workouts_menu_kb())
        return

    data = await state.get_data()
    workout_id = data.get("editing_workout_id")
    await state.set_state(None)

    result = await FitnessAPIClient.update_workout(workout_id, {"name": message.text.strip()})
    if result["status"] in (200, 204):
        await message.answer(
            success_msg("Тренировка обновлена!"),
            reply_markup=workouts_menu_kb(),
        )
    else:
        await message.answer(
            error_msg("Не удалось обновить."),
            reply_markup=workouts_menu_kb(),
        )


# ────────────── УДАЛЕНИЕ ТРЕНИРОВКИ ──────────────

@router.callback_query(F.data.startswith("del_workout:"))
async def del_workout_confirm(callback: CallbackQuery):
    await callback.answer()
    workout_id = int(callback.data.split(":")[1])
    await callback.message.answer(
        "🗑️ Удалить эту тренировку?",
        reply_markup=confirm_kb("workout", workout_id),
    )


@router.callback_query(F.data.startswith("confirm_workout:"))
async def del_workout_execute(callback: CallbackQuery):
    await callback.answer()
    workout_id = int(callback.data.split(":")[1])
    result = await FitnessAPIClient.delete_workout(workout_id)
    if result["status"] in (200, 204):
        await callback.message.edit_text(success_msg("Тренировка удалена."))
    else:
        await callback.message.edit_text(error_msg("Не удалось удалить."))
