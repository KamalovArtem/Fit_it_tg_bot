"""
Auth handler — регистрация и вход через email/password
"""

import re
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from aiogram.filters import Command

from services.auth_api import AuthAPIClient
from keyboards.keyboards import main_menu_kb, cancel_kb
from utils.states import AuthStates

router = Router()

EMAIL_RE = re.compile(r"^[\w\.\+\-]+@[\w\-]+\.[a-zA-Z]{2,}$")


def is_valid_email(email: str) -> bool:
    return bool(EMAIL_RE.match(email))


# ──────────────────── ВХОД ────────────────────

@router.message(F.text.in_(["🔐 Войти", "/login"]))
async def start_login(message: Message, state: FSMContext, is_authenticated: bool):
    if is_authenticated:
        await message.answer(
            "✅ Ты уже авторизован!",
            reply_markup=main_menu_kb(is_authenticated=True),
        )
        return

    await state.set_state(AuthStates.waiting_email_login)
    await message.answer(
        "🔐 <b>Вход в аккаунт</b>\n\nВведи свой <b>email</b>:",
        reply_markup=cancel_kb(),
    )


@router.message(AuthStates.waiting_email_login)
async def process_email_login(message: Message, state: FSMContext):
    if message.text == "❌ Отмена":
        await state.clear()
        await message.answer(
            "Отменено.", reply_markup=main_menu_kb(is_authenticated=False)
        )
        return

    email = message.text.strip()
    if not is_valid_email(email):
        await message.answer("❌ Некорректный email. Попробуй ещё раз:")
        return

    await state.update_data(login_email=email)
    await state.set_state(AuthStates.waiting_password_login)
    await message.answer("🔑 Теперь введи <b>пароль</b>:")


@router.message(AuthStates.waiting_password_login)
async def process_password_login(message: Message, state: FSMContext):
    if message.text == "❌ Отмена":
        await state.clear()
        await message.answer(
            "Отменено.", reply_markup=main_menu_kb(is_authenticated=False)
        )
        return

    data = await state.get_data()
    email = data.get("login_email")
    password = message.text.strip()

    # Удаляем сообщение с паролем для безопасности
    try:
        await message.delete()
    except Exception:
        pass

    await message.answer("⏳ Входим...")

    result = await AuthAPIClient.login(email, password)

    if result["status"] == 200:
        token = result["data"].get("access_token")

        # Получаем данные пользователя и сохраняем user_id в FSM
        me = await AuthAPIClient.get_me(token)
        user_email = me["data"].get("email", email)
        user_id = me["data"].get("id", 0)

        await state.update_data(token=token, user_id=user_id)
        await state.set_state(None)

        await message.answer(
            f"✅ <b>Добро пожаловать!</b>\n\n"
            f"Вы вошли как <code>{user_email}</code>",
            reply_markup=main_menu_kb(is_authenticated=True),
        )
    elif result["status"] == 401:
        await state.set_state(AuthStates.waiting_email_login)
        await message.answer(
            "❌ Неверный email или пароль.\nПопробуй снова — введи email:",
            reply_markup=cancel_kb(),
        )
    else:
        await state.clear()
        await message.answer(
            "❌ Ошибка сервера. Попробуй позже.",
            reply_markup=main_menu_kb(is_authenticated=False),
        )


# ──────────────────── РЕГИСТРАЦИЯ ────────────────────

@router.message(F.text.in_(["📝 Зарегистрироваться", "/register"]))
async def start_register(message: Message, state: FSMContext, is_authenticated: bool):
    if is_authenticated:
        await message.answer(
            "✅ Ты уже авторизован!",
            reply_markup=main_menu_kb(is_authenticated=True),
        )
        return

    await state.set_state(AuthStates.waiting_email_register)
    await message.answer(
        "📝 <b>Регистрация</b>\n\n"
        "Шаг 1/3: Введи свой <b>email</b>:",
        reply_markup=cancel_kb(),
    )


@router.message(AuthStates.waiting_email_register)
async def process_email_register(message: Message, state: FSMContext):
    if message.text == "❌ Отмена":
        await state.clear()
        await message.answer(
            "Отменено.", reply_markup=main_menu_kb(is_authenticated=False)
        )
        return

    email = message.text.strip()
    if not is_valid_email(email):
        await message.answer("❌ Некорректный email. Попробуй ещё раз:")
        return

    await state.update_data(reg_email=email)
    await state.set_state(AuthStates.waiting_password_register)
    await message.answer(
        "Шаг 2/3: Придумай <b>пароль</b> (минимум 6 символов):"
    )


@router.message(AuthStates.waiting_password_register)
async def process_password_register(message: Message, state: FSMContext):
    if message.text == "❌ Отмена":
        await state.clear()
        await message.answer(
            "Отменено.", reply_markup=main_menu_kb(is_authenticated=False)
        )
        return

    password = message.text.strip()
    try:
        await message.delete()
    except Exception:
        pass

    if len(password) < 6:
        await message.answer("❌ Пароль слишком короткий. Минимум 6 символов:")
        return

    await state.update_data(reg_password=password)
    await state.set_state(AuthStates.waiting_password_confirm)
    await message.answer("Шаг 3/3: Повтори <b>пароль</b> для подтверждения:")


@router.message(AuthStates.waiting_password_confirm)
async def process_password_confirm(message: Message, state: FSMContext):
    if message.text == "❌ Отмена":
        await state.clear()
        await message.answer(
            "Отменено.", reply_markup=main_menu_kb(is_authenticated=False)
        )
        return

    confirm = message.text.strip()
    try:
        await message.delete()
    except Exception:
        pass

    data = await state.get_data()
    email = data.get("reg_email")
    password = data.get("reg_password")

    if confirm != password:
        await message.answer(
            "❌ Пароли не совпадают! Повтори пароль:"
        )
        return

    await message.answer("⏳ Регистрируем аккаунт...")

    result = await AuthAPIClient.register(email, password)

    if result["status"] in (200, 201):
        # Сразу логинимся после регистрации
        login_result = await AuthAPIClient.login(email, password)
        if login_result["status"] == 200:
            token = login_result["data"].get("access_token")
            await state.update_data(token=token)
            await state.set_state(None)

            await message.answer(
                f"🎉 <b>Аккаунт создан!</b>\n\n"
                f"Ты зарегистрирован как <code>{email}</code>\n"
                f"Добро пожаловать в FitIt! 🏋️",
                reply_markup=main_menu_kb(is_authenticated=True),
            )
        else:
            await state.clear()
            await message.answer(
                "✅ Аккаунт создан! Теперь войди через 🔐 Войти.",
                reply_markup=main_menu_kb(is_authenticated=False),
            )
    elif result["status"] == 400:
        detail = result["data"].get("detail", "")
        if "already" in str(detail).lower() or "exist" in str(detail).lower():
            await message.answer(
                "❌ Этот email уже зарегистрирован. Попробуй войти.",
                reply_markup=main_menu_kb(is_authenticated=False),
            )
        else:
            await message.answer(f"❌ Ошибка регистрации: {detail}")
        await state.clear()
    else:
        await state.clear()
        await message.answer(
            "❌ Ошибка сервера. Попробуй позже.",
            reply_markup=main_menu_kb(is_authenticated=False),
        )


# ──────────────────── ВЫХОД ────────────────────

@router.message(F.text == "🚪 Выйти")
async def logout(message: Message, state: FSMContext):
    await state.clear()
    await message.answer(
        "👋 Ты вышел из аккаунта.\n\nДо встречи! 💪",
        reply_markup=main_menu_kb(is_authenticated=False),
    )
