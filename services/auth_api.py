"""
Клиент для Auth & Meals Backend (Zeiron — fit_it_backend)
Эндпоинты: /auth/*, /profile/*, /meals/*
"""

import aiohttp
from typing import Optional
from config import AUTH_BACKEND_URL


class AuthAPIClient:
    BASE = AUTH_BACKEND_URL

    # ──────────────────── AUTH ────────────────────

    @staticmethod
    async def register(email: str, password: str) -> dict:
        async with aiohttp.ClientSession() as s:
            r = await s.post(
                f"{AuthAPIClient.BASE}/auth/register",
                json={"email": email, "password": password},
            )
            return {"status": r.status, "data": await r.json()}

    @staticmethod
    async def login(email: str, password: str) -> dict:
        async with aiohttp.ClientSession() as s:
            r = await s.post(
                f"{AuthAPIClient.BASE}/auth/login",
                json={"email": email, "password": password},
            )
            return {"status": r.status, "data": await r.json()}

    @staticmethod
    async def get_me(token: str) -> dict:
        async with aiohttp.ClientSession() as s:
            r = await s.get(
                f"{AuthAPIClient.BASE}/auth/me",
                headers={"Authorization": f"Bearer {token}"},
            )
            return {"status": r.status, "data": await r.json()}

    # ──────────────────── PROFILE ────────────────────

    @staticmethod
    async def get_profile(token: str) -> dict:
        async with aiohttp.ClientSession() as s:
            r = await s.get(
                f"{AuthAPIClient.BASE}/profile/me",
                headers={"Authorization": f"Bearer {token}"},
            )
            return {"status": r.status, "data": await r.json()}

    @staticmethod
    async def update_profile(token: str, payload: dict) -> dict:
        async with aiohttp.ClientSession() as s:
            r = await s.patch(
                f"{AuthAPIClient.BASE}/profile/me",
                json=payload,
                headers={"Authorization": f"Bearer {token}"},
            )
            return {"status": r.status, "data": await r.json()}

    # ──────────────────── MEALS ────────────────────

    @staticmethod
    async def upload_meal_photo(token: str, photo_bytes: bytes, filename: str) -> dict:
        async with aiohttp.ClientSession() as s:
            data = aiohttp.FormData()
            data.add_field(
                "file",
                photo_bytes,
                filename=filename,
                content_type="image/jpeg",
            )
            r = await s.post(
                f"{AuthAPIClient.BASE}/meals/photo",
                data=data,
                headers={"Authorization": f"Bearer {token}"},
            )
            return {"status": r.status, "data": await r.json()}

    @staticmethod
    async def get_meals_day(token: str, date: Optional[str] = None) -> dict:
        params = {}
        if date:
            params["date"] = date
        async with aiohttp.ClientSession() as s:
            r = await s.get(
                f"{AuthAPIClient.BASE}/meals/day",
                params=params,
                headers={"Authorization": f"Bearer {token}"},
            )
            return {"status": r.status, "data": await r.json()}

    @staticmethod
    async def get_calories_day(token: str, date: Optional[str] = None) -> dict:
        params = {}
        if date:
            params["date"] = date
        async with aiohttp.ClientSession() as s:
            r = await s.get(
                f"{AuthAPIClient.BASE}/meals/calories/day",
                params=params,
                headers={"Authorization": f"Bearer {token}"},
            )
            return {"status": r.status, "data": await r.json()}

    @staticmethod
    async def get_calories_week(token: str) -> dict:
        async with aiohttp.ClientSession() as s:
            r = await s.get(
                f"{AuthAPIClient.BASE}/meals/calories/week",
                headers={"Authorization": f"Bearer {token}"},
            )
            return {"status": r.status, "data": await r.json()}

    @staticmethod
    async def update_meal(token: str, meal_id: int, payload: dict) -> dict:
        async with aiohttp.ClientSession() as s:
            r = await s.patch(
                f"{AuthAPIClient.BASE}/meals/{meal_id}",
                json=payload,
                headers={"Authorization": f"Bearer {token}"},
            )
            return {"status": r.status, "data": await r.json()}

    @staticmethod
    async def delete_meal(token: str, meal_id: int) -> dict:
        async with aiohttp.ClientSession() as s:
            r = await s.delete(
                f"{AuthAPIClient.BASE}/meals/{meal_id}",
                headers={"Authorization": f"Bearer {token}"},
            )
            return {"status": r.status}
