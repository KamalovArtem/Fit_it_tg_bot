"""
Клиент для Fitness Backend (Timur — app_exam)
Эндпоинты: /exercises, /workouts, /diets, /favorites
"""

import aiohttp
from typing import Optional
from config import FITNESS_BACKEND_URL


class FitnessAPIClient:
    BASE = FITNESS_BACKEND_URL

    # ──────────────────── EXERCISES ────────────────────

    @staticmethod
    async def get_exercises(
        skip: int = 0,
        limit: int = 20,
        muscle_group: Optional[str] = None,
        difficulty: Optional[str] = None,
    ) -> dict:
        params = {"skip": skip, "limit": limit}
        if muscle_group:
            params["muscle_group"] = muscle_group
        if difficulty:
            params["difficulty"] = difficulty
        async with aiohttp.ClientSession() as s:
            r = await s.get(f"{FitnessAPIClient.BASE}/exercises", params=params)
            return {"status": r.status, "data": await r.json()}

    @staticmethod
    async def get_exercise(exercise_id: int) -> dict:
        async with aiohttp.ClientSession() as s:
            r = await s.get(f"{FitnessAPIClient.BASE}/exercises/{exercise_id}")
            return {"status": r.status, "data": await r.json()}

    @staticmethod
    async def create_exercise(payload: dict) -> dict:
        async with aiohttp.ClientSession() as s:
            r = await s.post(
                f"{FitnessAPIClient.BASE}/exercises", json=payload
            )
            return {"status": r.status, "data": await r.json()}

    @staticmethod
    async def delete_exercise(exercise_id: int) -> dict:
        async with aiohttp.ClientSession() as s:
            r = await s.delete(
                f"{FitnessAPIClient.BASE}/exercises/{exercise_id}"
            )
            return {"status": r.status}

    # ──────────────────── WORKOUTS ────────────────────

    @staticmethod
    async def get_workouts(skip: int = 0, limit: int = 20) -> dict:
        async with aiohttp.ClientSession() as s:
            r = await s.get(
                f"{FitnessAPIClient.BASE}/workouts",
                params={"skip": skip, "limit": limit},
            )
            return {"status": r.status, "data": await r.json()}

    @staticmethod
    async def get_workout(workout_id: int) -> dict:
        async with aiohttp.ClientSession() as s:
            r = await s.get(
                f"{FitnessAPIClient.BASE}/workouts/{workout_id}"
            )
            return {"status": r.status, "data": await r.json()}

    @staticmethod
    async def create_workout(payload: dict) -> dict:
        async with aiohttp.ClientSession() as s:
            r = await s.post(
                f"{FitnessAPIClient.BASE}/workouts", json=payload
            )
            return {"status": r.status, "data": await r.json()}

    @staticmethod
    async def update_workout(workout_id: int, payload: dict) -> dict:
        async with aiohttp.ClientSession() as s:
            r = await s.patch(
                f"{FitnessAPIClient.BASE}/workouts/{workout_id}", json=payload
            )
            return {"status": r.status, "data": await r.json()}

    @staticmethod
    async def delete_workout(workout_id: int) -> dict:
        async with aiohttp.ClientSession() as s:
            r = await s.delete(
                f"{FitnessAPIClient.BASE}/workouts/{workout_id}"
            )
            return {"status": r.status}

    # ──────────────────── DIETS ────────────────────

    @staticmethod
    async def get_diets(skip: int = 0, limit: int = 20) -> dict:
        async with aiohttp.ClientSession() as s:
            r = await s.get(
                f"{FitnessAPIClient.BASE}/diets",
                params={"skip": skip, "limit": limit},
            )
            return {"status": r.status, "data": await r.json()}

    @staticmethod
    async def get_diet(diet_id: int) -> dict:
        async with aiohttp.ClientSession() as s:
            r = await s.get(f"{FitnessAPIClient.BASE}/diets/{diet_id}")
            return {"status": r.status, "data": await r.json()}

    @staticmethod
    async def create_diet(payload: dict) -> dict:
        async with aiohttp.ClientSession() as s:
            r = await s.post(
                f"{FitnessAPIClient.BASE}/diets", json=payload
            )
            return {"status": r.status, "data": await r.json()}

    @staticmethod
    async def delete_diet(diet_id: int) -> dict:
        async with aiohttp.ClientSession() as s:
            r = await s.delete(f"{FitnessAPIClient.BASE}/diets/{diet_id}")
            return {"status": r.status}

    # ──────────────────── FAVORITES ────────────────────

    @staticmethod
    async def get_favorites() -> dict:
        async with aiohttp.ClientSession() as s:
            r = await s.get(f"{FitnessAPIClient.BASE}/favorites")
            return {"status": r.status, "data": await r.json()}

    @staticmethod
    async def add_favorite(payload: dict) -> dict:
        async with aiohttp.ClientSession() as s:
            r = await s.post(
                f"{FitnessAPIClient.BASE}/favorites", json=payload
            )
            return {"status": r.status, "data": await r.json()}

    @staticmethod
    async def delete_favorite(favorite_id: int) -> dict:
        async with aiohttp.ClientSession() as s:
            r = await s.delete(
                f"{FitnessAPIClient.BASE}/favorites/{favorite_id}"
            )
            return {"status": r.status}
