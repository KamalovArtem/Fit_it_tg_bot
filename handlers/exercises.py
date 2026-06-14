"""
Exercises handler — список, просмотр, создание, фильтрация по группе мышц
"""

from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext

from services.fitness_api import FitnessAPIClient
from keyboards.keyboards import (
    main_menu_kb,
    exercises_menu_kb,
    exercises_list_kb,
    exercise_actions_kb,
    muscle_groups_kb,
    MUSCLE_GROUPS,
    cancel_kb,
    confirm_kb,
)
from utils.formatters import (
    auth_required_msg,
    error_msg,
    fmt_exercise,
    success_msg,
)
from utils.states import ExerciseStates

router = Router()

DIFFICULTY_OPTIONS = ["Начальный", "Средний", "Продвинутый"]


# ────────────── РАЗДЕЛ ──────────────

@router.message(F.text == "💪 Упражнения")
async def exercises_section(message: Message, is_authenticated: bool):
    if not is_authenticated:
        await message.answer(auth_required_msg(), reply_markup=main_menu_kb(False))
        return
    await message.answer(
        "💪 <b>Упражнения</b>\n\nВыбери действие 👇",
        reply_markup=exercises_menu_kb(),
    )


# ────────────── СПИСОК ──────────────

@router.message(F.text == "📋 Все упражнения")
@router.callback_query(F.data == "exercises_list_all")
async def list_exercises(event, state: FSMContext, is_authenticated: bool = True):
    if isinstance(event, CallbackQuery):
        await event.answer()
        msg = event.message
        edit = True
    else:
        msg = event
        edit = False

    if not is_authenticated:
        await msg.answer(auth_required_msg(), reply_markup=main_menu_kb(False))
        return

    if not edit:
        await msg.answer("⏳ Загружаем упражнения...")

    result = await FitnessAPIClient.get_exercises(limit=100)

    if result["status"] == 200:
        exercises = result["data"]
        if not exercises:
            text = (
                "💪 <b>Упражнения</b>\n\n"
                "База пустая. Добавь первое упражнение!"
            )
            await msg.answer(text, reply_markup=exercises_menu_kb())
            return

        await state.update_data(exercises_cache=exercises)
        text = f"💪 <b>Все упражнения</b> ({len(exercises)} шт.)\n\nВыбери упражнение 👇"
        if edit:
            await msg.edit_text(text, reply_markup=exercises_list_kb(exercises, page=0))
        else:
            await msg.answer(text, reply_markup=exercises_list_kb(exercises, page=0))
    else:
        await msg.answer(error_msg("Не удалось загрузить упражнения."))


@router.callback_query(F.data.startswith("exercises_page:"))
async def exercises_paginate(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    page = int(callback.data.split(":")[1])
    data = await state.get_data()
    exercises = data.get("exercises_cache", [])
    await callback.message.edit_reply_markup(
        reply_markup=exercises_list_kb(exercises, page=page)
    )


# ────────────── ФИЛЬТР ПО МЫШЦАМ ──────────────

@router.message(F.text == "🔍 Поиск по мышцам")
async def filter_by_muscle(message: Message, is_authenticated: bool):
    if not is_authenticated:
        await message.answer(auth_required_msg(), reply_markup=main_menu_kb(False))
        return
    await message.answer(
        "🔍 <b>Поиск по группе мышц</b>\n\nВыбери группу 👇",
        reply_markup=muscle_groups_kb(),
    )


@router.callback_query(F.data.startswith("muscle:"))
async def filter_exercises_by_muscle(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    muscle = callback.data.split(":")[1]
    label = next((l for l, v in MUSCLE_GROUPS if v == muscle), muscle)

    result = await FitnessAPIClient.get_exercises(muscle_group=muscle, limit=100)

    if result["status"] == 200:
        exercises = result["data"]
        if not exercises:
            await callback.message.edit_text(
                f"🔍 <b>{label}</b>\n\nУпражнений не найдено. Попробуй другую группу.",
                reply_markup=muscle_groups_kb(),
            )
            return

        await state.update_data(exercises_cache=exercises)
        await callback.message.edit_text(
            f"{label}: <b>{len(exercises)} упражнений</b>\n\nВыбери 👇",
            reply_markup=exercises_list_kb(exercises, page=0),
        )
    else:
        await callback.message.edit_text(error_msg("Ошибка загрузки."))


# ────────────── ПРОСМОТР ──────────────

@router.callback_query(F.data.startswith("exercise:"))
async def view_exercise(callback: CallbackQuery):
    await callback.answer()
    exercise_id = int(callback.data.split(":")[1])
    result = await FitnessAPIClient.get_exercise(exercise_id)

    if result["status"] == 200:
        text = fmt_exercise(result["data"])
        await callback.message.answer(
            text,
            reply_markup=exercise_actions_kb(exercise_id),
        )
    else:
        await callback.message.answer(error_msg("Упражнение не найдено."))


# ────────────── СОЗДАНИЕ ──────────────

@router.message(F.text == "➕ Добавить упражнение")
async def create_exercise_start(message: Message, state: FSMContext, is_authenticated: bool):
    if not is_authenticated:
        await message.answer(auth_required_msg(), reply_markup=main_menu_kb(False))
        return
    await state.set_state(ExerciseStates.waiting_name)
    await message.answer(
        "➕ <b>Новое упражнение</b>\n\n"
        "Шаг 1/6: Введи <b>название</b>:",
        reply_markup=cancel_kb(),
    )


@router.message(ExerciseStates.waiting_name)
async def ex_name(message: Message, state: FSMContext):
    if message.text == "❌ Отмена":
        await state.clear()
        await message.answer("Отменено.", reply_markup=exercises_menu_kb())
        return
    await state.update_data(ex_name=message.text.strip())
    await state.set_state(ExerciseStates.waiting_description)
    await message.answer("Шаг 2/6: Введи <b>описание</b> техники (или /skip):")


@router.message(ExerciseStates.waiting_description)
async def ex_description(message: Message, state: FSMContext):
    if message.text == "❌ Отмена":
        await state.clear()
        await message.answer("Отменено.", reply_markup=exercises_menu_kb())
        return
    desc = "" if message.text == "/skip" else message.text.strip()
    await state.update_data(ex_desc=desc)
    await state.set_state(ExerciseStates.waiting_muscle_group)
    groups = "\n".join(f"• <code>{v}</code> — {l}" for l, v in MUSCLE_GROUPS)
    await message.answer(
        f"Шаг 3/6: Введи <b>группу мышц</b>:\n\n{groups}"
    )


@router.message(ExerciseStates.waiting_muscle_group)
async def ex_muscle(message: Message, state: FSMContext):
    if message.text == "❌ Отмена":
        await state.clear()
        await message.answer("Отменено.", reply_markup=exercises_menu_kb())
        return
    muscle = message.text.strip()
    await state.update_data(ex_muscle=muscle)
    await state.set_state(ExerciseStates.waiting_difficulty)
    await message.answer(
        "Шаг 4/6: <b>Сложность</b>:\n"
        "• <code>Начальный</code>\n"
        "• <code>Средний</code>\n"
        "• <code>Продвинутый</code>"
    )


@router.message(ExerciseStates.waiting_difficulty)
async def ex_difficulty(message: Message, state: FSMContext):
    if message.text == "❌ Отмена":
        await state.clear()
        await message.answer("Отменено.", reply_markup=exercises_menu_kb())
        return
    difficulty = message.text.strip()
    if difficulty not in DIFFICULTY_OPTIONS:
        await message.answer(f"❌ Выбери из: {', '.join(DIFFICULTY_OPTIONS)}")
        return
    await state.update_data(ex_difficulty=difficulty)
    await state.set_state(ExerciseStates.waiting_sets)
    await message.answer("Шаг 5/6: Сколько <b>подходов</b>? (или /skip):")


@router.message(ExerciseStates.waiting_sets)
async def ex_sets(message: Message, state: FSMContext):
    if message.text == "❌ Отмена":
        await state.clear()
        await message.answer("Отменено.", reply_markup=exercises_menu_kb())
        return
    sets = None
    if message.text != "/skip":
        try:
            sets = int(message.text.strip())
        except ValueError:
            await message.answer("❌ Введи число:")
            return
    await state.update_data(ex_sets=sets)
    await state.set_state(ExerciseStates.waiting_reps)
    await message.answer("Шаг 6/6: Сколько <b>повторений</b>? (или /skip):")


@router.message(ExerciseStates.waiting_reps)
async def ex_reps(message: Message, state: FSMContext):
    if message.text == "❌ Отмена":
        await state.clear()
        await message.answer("Отменено.", reply_markup=exercises_menu_kb())
        return

    reps = None
    if message.text != "/skip":
        try:
            reps = int(message.text.strip())
        except ValueError:
            await message.answer("❌ Введи число:")
            return

    data = await state.get_data()
    await state.set_state(None)

    payload = {
        "name": data["ex_name"],
        "description": data.get("ex_desc", ""),
        "muscle_group": data.get("ex_muscle", ""),
        "difficulty": data.get("ex_difficulty", "Средний"),
    }
    if data.get("ex_sets") is not None:
        payload["sets"] = data["ex_sets"]
    if reps is not None:
        payload["reps"] = reps

    result = await FitnessAPIClient.create_exercise(payload)

    if result["status"] in (200, 201):
        await message.answer(
            f"✅ <b>Упражнение добавлено!</b>\n\n"
            f"💪 <b>{data['ex_name']}</b>\n"
            f"🦾 Мышцы: {data.get('ex_muscle', '—')}\n"
            f"⚡ Сложность: {data.get('ex_difficulty', '—')}",
            reply_markup=exercises_menu_kb(),
        )
    else:
        await message.answer(
            error_msg("Не удалось добавить упражнение."),
            reply_markup=exercises_menu_kb(),
        )


# ────────────── УДАЛЕНИЕ ──────────────

@router.callback_query(F.data.startswith("del_exercise:"))
async def del_exercise_confirm(callback: CallbackQuery):
    await callback.answer()
    exercise_id = int(callback.data.split(":")[1])
    await callback.message.answer(
        "🗑️ Удалить это упражнение?",
        reply_markup=confirm_kb("exercise", exercise_id),
    )


@router.callback_query(F.data.startswith("confirm_exercise:"))
async def del_exercise_execute(callback: CallbackQuery):
    await callback.answer()
    exercise_id = int(callback.data.split(":")[1])
    result = await FitnessAPIClient.delete_exercise(exercise_id)
    if result["status"] in (200, 204):
        await callback.message.edit_text(success_msg("Упражнение удалено."))
    else:
        await callback.message.edit_text(error_msg("Не удалось удалить."))
