"""
Diets handler — список, просмотр, создание диет
"""

from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext

from services.fitness_api import FitnessAPIClient
from keyboards.keyboards import (
    main_menu_kb,
    diets_menu_kb,
    diets_list_kb,
    diet_actions_kb,
    cancel_kb,
    confirm_kb,
)
from utils.formatters import auth_required_msg, error_msg, fmt_diet, success_msg
from utils.states import DietStates

router = Router()


# ────────────── РАЗДЕЛ ──────────────

@router.message(F.text == "🥗 Диеты")
async def diets_section(message: Message, is_authenticated: bool):
    if not is_authenticated:
        await message.answer(auth_required_msg(), reply_markup=main_menu_kb(False))
        return
    await message.answer(
        "🥗 <b>Диеты</b>\n\n"
        "Здесь хранятся программы питания от пользователей.\n"
        "Выбери действие 👇",
        reply_markup=diets_menu_kb(),
    )


# ────────────── СПИСОК ──────────────

@router.message(F.text == "📋 Все диеты")
@router.callback_query(F.data == "diets_list")
async def list_diets(event, state: FSMContext, is_authenticated: bool = True):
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
        await msg.answer("⏳ Загружаем диеты...")

    result = await FitnessAPIClient.get_diets(limit=100)

    if result["status"] == 200:
        diets = result["data"]
        if not diets:
            text = (
                "🥗 <b>Диеты</b>\n\n"
                "Пока нет ни одной диеты.\n"
                "Создай свою программу питания!"
            )
            await msg.answer(text, reply_markup=diets_menu_kb())
            return

        await state.update_data(diets_cache=diets)
        text = f"🥗 <b>Все диеты</b> ({len(diets)} шт.)\n\nВыбери диету 👇"
        if edit:
            await msg.edit_text(text, reply_markup=diets_list_kb(diets, page=0))
        else:
            await msg.answer(text, reply_markup=diets_list_kb(diets, page=0))
    else:
        await msg.answer(error_msg("Не удалось загрузить диеты."))


@router.callback_query(F.data.startswith("diets_page:"))
async def diets_paginate(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    page = int(callback.data.split(":")[1])
    data = await state.get_data()
    diets = data.get("diets_cache", [])
    await callback.message.edit_reply_markup(
        reply_markup=diets_list_kb(diets, page=page)
    )


# ────────────── ПРОСМОТР ──────────────

@router.callback_query(F.data.startswith("diet:"))
async def view_diet(callback: CallbackQuery):
    await callback.answer()
    diet_id = int(callback.data.split(":")[1])
    result = await FitnessAPIClient.get_diet(diet_id)

    if result["status"] == 200:
        text = fmt_diet(result["data"])
        await callback.message.answer(
            text,
            reply_markup=diet_actions_kb(diet_id),
        )
    else:
        await callback.message.answer(error_msg("Диета не найдена."))


# ────────────── СОЗДАНИЕ ──────────────

@router.message(F.text == "➕ Создать диету")
@router.callback_query(F.data == "create_diet")
async def create_diet_start(event, state: FSMContext, is_authenticated: bool = True):
    if isinstance(event, CallbackQuery):
        await event.answer()
        msg = event.message
    else:
        msg = event

    if not is_authenticated:
        await msg.answer(auth_required_msg(), reply_markup=main_menu_kb(False))
        return

    await state.set_state(DietStates.waiting_name)
    await msg.answer(
        "➕ <b>Создание диеты</b>\n\n"
        "Шаг 1/6: Введи <b>название</b> диеты:",
        reply_markup=cancel_kb(),
    )


@router.message(DietStates.waiting_name)
async def diet_name(message: Message, state: FSMContext):
    if message.text == "❌ Отмена":
        await state.clear()
        await message.answer("Отменено.", reply_markup=diets_menu_kb())
        return
    await state.update_data(d_name=message.text.strip())
    await state.set_state(DietStates.waiting_description)
    await message.answer("Шаг 2/6: <b>Описание</b> диеты (или /skip):")


@router.message(DietStates.waiting_description)
async def diet_description(message: Message, state: FSMContext):
    if message.text == "❌ Отмена":
        await state.clear()
        await message.answer("Отменено.", reply_markup=diets_menu_kb())
        return
    desc = "" if message.text == "/skip" else message.text.strip()
    await state.update_data(d_desc=desc)
    await state.set_state(DietStates.waiting_calories)
    await message.answer("Шаг 3/6: <b>Калорийность</b> в день (ккал, или /skip):")


@router.message(DietStates.waiting_calories)
async def diet_calories(message: Message, state: FSMContext):
    if message.text == "❌ Отмена":
        await state.clear()
        await message.answer("Отменено.", reply_markup=diets_menu_kb())
        return
    cal = None
    if message.text != "/skip":
        try:
            cal = int(message.text.strip())
        except ValueError:
            await message.answer("❌ Введи число калорий:")
            return
    await state.update_data(d_cal=cal)
    await state.set_state(DietStates.waiting_protein)
    await message.answer("Шаг 4/6: <b>Белки</b> в граммах (или /skip):")


@router.message(DietStates.waiting_protein)
async def diet_protein(message: Message, state: FSMContext):
    if message.text == "❌ Отмена":
        await state.clear()
        await message.answer("Отменено.", reply_markup=diets_menu_kb())
        return
    p = None
    if message.text != "/skip":
        try:
            p = float(message.text.strip().replace(",", "."))
        except ValueError:
            await message.answer("❌ Введи число:")
            return
    await state.update_data(d_protein=p)
    await state.set_state(DietStates.waiting_fats)
    await message.answer("Шаг 5/6: <b>Жиры</b> в граммах (или /skip):")


@router.message(DietStates.waiting_fats)
async def diet_fats(message: Message, state: FSMContext):
    if message.text == "❌ Отмена":
        await state.clear()
        await message.answer("Отменено.", reply_markup=diets_menu_kb())
        return
    f = None
    if message.text != "/skip":
        try:
            f = float(message.text.strip().replace(",", "."))
        except ValueError:
            await message.answer("❌ Введи число:")
            return
    await state.update_data(d_fats=f)
    await state.set_state(DietStates.waiting_carbs)
    await message.answer("Шаг 6/6: <b>Углеводы</b> в граммах (или /skip):")


@router.message(DietStates.waiting_carbs)
async def diet_carbs(message: Message, state: FSMContext):
    if message.text == "❌ Отмена":
        await state.clear()
        await message.answer("Отменено.", reply_markup=diets_menu_kb())
        return

    carbs = None
    if message.text != "/skip":
        try:
            carbs = float(message.text.strip().replace(",", "."))
        except ValueError:
            await message.answer("❌ Введи число:")
            return

    data = await state.get_data()
    await state.set_state(None)

    payload = {
        "name": data["d_name"],
        "description": data.get("d_desc", ""),
    }
    if data.get("d_cal") is not None:
        payload["calories"] = data["d_cal"]
    if data.get("d_protein") is not None:
        payload["protein"] = data["d_protein"]
    if data.get("d_fats") is not None:
        payload["fats"] = data["d_fats"]
    if carbs is not None:
        payload["carbs"] = carbs

    result = await FitnessAPIClient.create_diet(payload)

    if result["status"] in (200, 201):
        d = result["data"]
        cal_str = f"{data.get('d_cal')} ккал" if data.get("d_cal") else "не указано"
        await message.answer(
            f"✅ <b>Диета создана!</b>\n\n"
            f"🥗 <b>{data['d_name']}</b>\n"
            f"🔥 Калорийность: {cal_str}",
            reply_markup=diets_menu_kb(),
        )
    else:
        await message.answer(
            error_msg("Не удалось создать диету."),
            reply_markup=diets_menu_kb(),
        )


# ────────────── УДАЛЕНИЕ ──────────────

@router.callback_query(F.data.startswith("del_diet:"))
async def del_diet_confirm(callback: CallbackQuery):
    await callback.answer()
    diet_id = int(callback.data.split(":")[1])
    await callback.message.answer(
        "🗑️ Удалить эту диету?",
        reply_markup=confirm_kb("diet", diet_id),
    )


@router.callback_query(F.data.startswith("confirm_diet:"))
async def del_diet_execute(callback: CallbackQuery):
    await callback.answer()
    diet_id = int(callback.data.split(":")[1])
    result = await FitnessAPIClient.delete_diet(diet_id)
    if result["status"] in (200, 204):
        await callback.message.edit_text(success_msg("Диета удалена."))
    else:
        await callback.message.edit_text(error_msg("Не удалось удалить."))
