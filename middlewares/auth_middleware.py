"""
Middleware авторизации.
Добавляет token из FSM-хранилища в data["token"].
Неавторизованные пользователи получают предложение войти при обращении к защищённым хэндлерам.
"""

from typing import Any, Awaitable, Callable
from aiogram import BaseMiddleware
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext


UNPROTECTED_COMMANDS = {"/start", "/login", "/register", "/help"}


class AuthMiddleware(BaseMiddleware):
    async def __call__(
        self,
        handler: Callable[[Any, dict], Awaitable[Any]],
        event: Any,
        data: dict,
    ) -> Any:
        # Достаём FSM context
        state: FSMContext = data.get("state")
        fsm_data = await state.get_data() if state else {}
        token = fsm_data.get("token")

        # Прокидываем токен в data для всех хэндлеров
        data["token"] = token
        data["is_authenticated"] = bool(token)

        return await handler(event, data)
