"""
Profile handler — просмотр и редактирование профиля
"""

from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext

from services.auth_api import AuthAPIClient
from keyboards.keyboards import main_menu_kb, cancel_kb, profile_kb
from utils.formatters import fmt_profile, auth_required_msg, error_msg, success_msg
from utils.states import ProfileStates

router = Router()


@router.message(F.text == "👤 Профиль")
async def show_profile(message: Message, state: FSMContext, token: str, is_authenticated: bool):
    if not is_authenticated:
        await message.answer(auth_required_msg(), reply_markup=main_menu_kb(False))
        return

    await message.answer("⏳ Загружаем профиль...")
    result = await AuthAPIClient.get_profile(token)

    if result["status"] == 200:
        text = fmt_profile(result["data"])
        await message.answer(text, reply_markup=profile_kb())
    else:
        await message.answer(error_msg("Не удалось загрузить профиль."))


@router.callback_query(F.data == "edit_profile")
async def start_edit_profile(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    await state.set_state(ProfileStates.editing_name)
    await callback.message.answer(
        "✏️ <b>Редактирование профиля</b>\n\n"
        "Введи своё <b>имя</b> (или /skip для пропуска):",
        reply_markup=cancel_kb(),
    )


@router.message(ProfileStates.editing_name)
async def profile_edit_name(message: Message, state: FSMContext):
    if message.text == "❌ Отмена":
        await state.clear()
        await message.answer("Отменено.", reply_markup=main_menu_kb(True))
        return

    name = None if message.text == "/skip" else message.text.strip()
    await state.update_data(upd_name=name)
    await state.set_state(ProfileStates.editing_age)
    await message.answer("Введи <b>возраст</b> (или /skip):")


@router.message(ProfileStates.editing_age)
async def profile_edit_age(message: Message, state: FSMContext):
    if message.text == "❌ Отмена":
        await state.clear()
        await message.answer("Отменено.", reply_markup=main_menu_kb(True))
        return

    age = None
    if message.text != "/skip":
        try:
            age = int(message.text.strip())
            if not 5 <= age <= 120:
                await message.answer("❌ Введи реальный возраст (5–120):")
                return
        except ValueError:
            await message.answer("❌ Введи число:")
            return

    await state.update_data(upd_age=age)
    await state.set_state(ProfileStates.editing_weight)
    await message.answer("Введи <b>вес</b> в кг (или /skip):")


@router.message(ProfileStates.editing_weight)
async def profile_edit_weight(message: Message, state: FSMContext):
    if message.text == "❌ Отмена":
        await state.clear()
        await message.answer("Отменено.", reply_markup=main_menu_kb(True))
        return

    weight = None
    if message.text != "/skip":
        try:
            weight = float(message.text.strip().replace(",", "."))
            if not 20 <= weight <= 500:
                await message.answer("❌ Введи реальный вес (20–500 кг):")
                return
        except ValueError:
            await message.answer("❌ Введи число:")
            return

    await state.update_data(upd_weight=weight)
    await state.set_state(ProfileStates.editing_height)
    await message.answer("Введи <b>рост</b> в см (или /skip):")


@router.message(ProfileStates.editing_height)
async def profile_edit_height(message: Message, state: FSMContext):
    if message.text == "❌ Отмена":
        await state.clear()
        await message.answer("Отменено.", reply_markup=main_menu_kb(True))
        return

    height = None
    if message.text != "/skip":
        try:
            height = float(message.text.strip().replace(",", "."))
            if not 50 <= height <= 300:
                await message.answer("❌ Введи реальный рост (50–300 см):")
                return
        except ValueError:
            await message.answer("❌ Введи число:")
            return

    await state.update_data(upd_height=height)
    await state.set_state(ProfileStates.editing_goal)
    await message.answer(
        "Введи свою <b>цель</b> (например: похудение, набор массы, поддержание формы) или /skip:"
    )


@router.message(ProfileStates.editing_goal)
async def profile_edit_goal(message: Message, state: FSMContext, token: str):
    if message.text == "❌ Отмена":
        await state.clear()
        await message.answer("Отменено.", reply_markup=main_menu_kb(True))
        return

    goal = None if message.text == "/skip" else message.text.strip()
    data = await state.get_data()

    payload = {}
    if data.get("upd_name") is not None:
        payload["name"] = data["upd_name"]
    if data.get("upd_age") is not None:
        payload["age"] = data["upd_age"]
    if data.get("upd_weight") is not None:
        payload["weight"] = data["upd_weight"]
    if data.get("upd_height") is not None:
        payload["height"] = data["upd_height"]
    if goal is not None:
        payload["goal"] = goal

    await state.set_state(None)

    if not payload:
        await message.answer("Ничего не изменено.", reply_markup=main_menu_kb(True))
        return

    result = await AuthAPIClient.update_profile(token, payload)
    if result["status"] in (200, 204):
        await message.answer(
            success_msg("Профиль обновлён! 👤"),
            reply_markup=main_menu_kb(True),
        )
    else:
        await message.answer(
            error_msg("Не удалось обновить профиль."),
            reply_markup=main_menu_kb(True),
        )
