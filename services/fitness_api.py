"""
Клиент для Fitness Backend (Timur — app_exam)
"""

import httpx
import json
import logging
from typing import Optional
from config import FITNESS_BACKEND_URL

NGROK_HEADERS = {"ngrok-skip-browser-warning": "true"}
logger = logging.getLogger(__name__)


def safe_json(response) -> dict:
    try:
        text = response.text
        logger.debug(f"Response body: {text[:500]}")
        if not text or not text.strip():
            return {}
        return json.loads(text)
    except Exception as e:
        logger.error(f"JSON parse error: {e}")
        return {}


class FitnessAPIClient:
    BASE = FITNESS_BACKEND_URL

    @staticmethod
    async def get_exercises(skip=0, limit=20, muscle_group=None, difficulty=None):
        params = {"skip": skip, "limit": limit}
        if muscle_group: params["muscle_group"] = muscle_group
        if difficulty: params["difficulty"] = difficulty
        url = f"{FitnessAPIClient.BASE}/exercises/"
        logger.info(f"GET {url}")
        async with httpx.AsyncClient(follow_redirects=True) as client:
            r = await client.get(url, params=params, headers=NGROK_HEADERS)
            logger.info(f"Response: {r.status_code}")
            return {"status": r.status_code, "data": safe_json(r)}

    @staticmethod
    async def get_exercise(exercise_id: int):
        url = f"{FitnessAPIClient.BASE}/exercises/{exercise_id}"
        logger.info(f"GET {url}")
        async with httpx.AsyncClient(follow_redirects=True) as client:
            r = await client.get(url, headers=NGROK_HEADERS)
            logger.info(f"Response: {r.status_code}")
            return {"status": r.status_code, "data": safe_json(r)}

    @staticmethod
    async def create_exercise(payload: dict):
        url = f"{FitnessAPIClient.BASE}/exercises/"
        logger.info(f"POST {url} payload={payload}")
        async with httpx.AsyncClient(follow_redirects=True) as client:
            r = await client.post(url, json=payload, headers=NGROK_HEADERS)
            logger.info(f"Response: {r.status_code}")
            return {"status": r.status_code, "data": safe_json(r)}

    @staticmethod
    async def delete_exercise(exercise_id: int):
        url = f"{FitnessAPIClient.BASE}/exercises/{exercise_id}"
        logger.info(f"DELETE {url}")
        async with httpx.AsyncClient(follow_redirects=True) as client:
            r = await client.delete(url, headers=NGROK_HEADERS)
            logger.info(f"Response: {r.status_code}")
            return {"status": r.status_code}

    @staticmethod
    async def get_workouts(skip=0, limit=20):
        url = f"{FitnessAPIClient.BASE}/workouts/"
        logger.info(f"GET {url}")
        async with httpx.AsyncClient(follow_redirects=True) as client:
            r = await client.get(url, params={"skip": skip, "limit": limit}, headers=NGROK_HEADERS)
            logger.info(f"Response: {r.status_code}")
            return {"status": r.status_code, "data": safe_json(r)}

    @staticmethod
    async def get_workout(workout_id: int):
        url = f"{FitnessAPIClient.BASE}/workouts/{workout_id}"
        logger.info(f"GET {url}")
        async with httpx.AsyncClient(follow_redirects=True) as client:
            r = await client.get(url, headers=NGROK_HEADERS)
            logger.info(f"Response: {r.status_code}")
            return {"status": r.status_code, "data": safe_json(r)}

    @staticmethod
    async def create_workout(payload: dict):
        url = f"{FitnessAPIClient.BASE}/workouts/"
        logger.info(f"POST {url} payload={payload}")
        async with httpx.AsyncClient(follow_redirects=True) as client:
            r = await client.post(url, json=payload, headers=NGROK_HEADERS)
            logger.info(f"Response: {r.status_code}")
            return {"status": r.status_code, "data": safe_json(r)}

    @staticmethod
    async def update_workout(workout_id: int, payload: dict):
        url = f"{FitnessAPIClient.BASE}/workouts/{workout_id}"
        logger.info(f"PATCH {url} payload={payload}")
        async with httpx.AsyncClient(follow_redirects=True) as client:
            r = await client.patch(url, json=payload, headers=NGROK_HEADERS)
            logger.info(f"Response: {r.status_code}")
            return {"status": r.status_code, "data": safe_json(r)}

    @staticmethod
    async def delete_workout(workout_id: int):
        url = f"{FitnessAPIClient.BASE}/workouts/{workout_id}"
        logger.info(f"DELETE {url}")
        async with httpx.AsyncClient(follow_redirects=True) as client:
            r = await client.delete(url, headers=NGROK_HEADERS)
            logger.info(f"Response: {r.status_code}")
            return {"status": r.status_code}

    @staticmethod
    async def get_diets(skip=0, limit=20):
        url = f"{FitnessAPIClient.BASE}/diets/"
        logger.info(f"GET {url}")
        async with httpx.AsyncClient(follow_redirects=True) as client:
            r = await client.get(url, params={"skip": skip, "limit": limit}, headers=NGROK_HEADERS)
            logger.info(f"Response: {r.status_code}")
            return {"status": r.status_code, "data": safe_json(r)}

    @staticmethod
    async def get_diet(diet_id: int):
        url = f"{FitnessAPIClient.BASE}/diets/{diet_id}"
        logger.info(f"GET {url}")
        async with httpx.AsyncClient(follow_redirects=True) as client:
            r = await client.get(url, headers=NGROK_HEADERS)
            logger.info(f"Response: {r.status_code}")
            return {"status": r.status_code, "data": safe_json(r)}

    @staticmethod
    async def create_diet(payload: dict):
        url = f"{FitnessAPIClient.BASE}/diets/"
        logger.info(f"POST {url} payload={payload}")
        async with httpx.AsyncClient(follow_redirects=True) as client:
            r = await client.post(url, json=payload, headers=NGROK_HEADERS)
            logger.info(f"Response: {r.status_code}")
            return {"status": r.status_code, "data": safe_json(r)}

    @staticmethod
    async def delete_diet(diet_id: int):
        url = f"{FitnessAPIClient.BASE}/diets/{diet_id}"
        logger.info(f"DELETE {url}")
        async with httpx.AsyncClient(follow_redirects=True) as client:
            r = await client.delete(url, headers=NGROK_HEADERS)
            logger.info(f"Response: {r.status_code}")
            return {"status": r.status_code}

    @staticmethod
    async def get_favorites():
        url = f"{FitnessAPIClient.BASE}/favorites/"
        logger.info(f"GET {url}")
        async with httpx.AsyncClient(follow_redirects=True) as client:
            r = await client.get(url, headers=NGROK_HEADERS)
            logger.info(f"Response: {r.status_code}")
            return {"status": r.status_code, "data": safe_json(r)}

    @staticmethod
    async def add_favorite(payload: dict):
        url = f"{FitnessAPIClient.BASE}/favorites/"
        logger.info(f"POST {url} payload={payload}")
        async with httpx.AsyncClient(follow_redirects=True) as client:
            r = await client.post(url, json=payload, headers=NGROK_HEADERS)
            logger.info(f"Response: {r.status_code}")
            return {"status": r.status_code, "data": safe_json(r)}

    @staticmethod
    async def delete_favorite(favorite_id: int):
        url = f"{FitnessAPIClient.BASE}/favorites/{favorite_id}"
        logger.info(f"DELETE {url}")
        async with httpx.AsyncClient(follow_redirects=True) as client:
            r = await client.delete(url, headers=NGROK_HEADERS)
            logger.info(f"Response: {r.status_code}")
            return {"status": r.status_code}
