from typing import Any, Awaitable, Callable
from aiogram import BaseMiddleware
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext


class AuthMiddleware(BaseMiddleware):
    async def __call__(self, handler, event, data):
        state: FSMContext = data.get("state")
        fsm_data = await state.get_data() if state else {}
        token = fsm_data.get("token")
        user_id = fsm_data.get("user_id", 0)

        data["token"] = token
        data["user_id"] = user_id
        data["is_authenticated"] = bool(token)

        return await handler(event, data)
