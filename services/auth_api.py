"""
Клиент для Auth & Meals Backend (Zeiron — fit_it_backend)
"""

import httpx
import json
import logging
from typing import Optional
from config import AUTH_BACKEND_URL

NGROK_HEADERS = {"ngrok-skip-browser-warning": "true"}
logger = logging.getLogger(__name__)


def safe_json(response) -> dict:
    try:
        text = response.text
        if not text or not text.strip():
            return {}
        return json.loads(text)
    except Exception as e:
        logger.error(f"JSON parse error: {e}")
        return {}


class AuthAPIClient:
    BASE = AUTH_BACKEND_URL

    @staticmethod
    async def register(email: str, password: str) -> dict:
        url = f"{AuthAPIClient.BASE}/auth/register"
        logger.info(f"POST {url}")
        async with httpx.AsyncClient(follow_redirects=True) as client:
            r = await client.post(url, json={"email": email, "password": password}, headers=NGROK_HEADERS)
            logger.info(f"Response: {r.status_code}")
            return {"status": r.status_code, "data": safe_json(r)}

    @staticmethod
    async def login(email: str, password: str) -> dict:
        url = f"{AuthAPIClient.BASE}/auth/login"
        logger.info(f"POST {url}")
        async with httpx.AsyncClient(follow_redirects=True) as client:
            r = await client.post(url, json={"email": email, "password": password}, headers=NGROK_HEADERS)
            logger.info(f"Response: {r.status_code}")
            return {"status": r.status_code, "data": safe_json(r)}

    @staticmethod
    async def get_me(token: str) -> dict:
        url = f"{AuthAPIClient.BASE}/auth/me"
        async with httpx.AsyncClient(follow_redirects=True) as client:
            r = await client.get(url, headers={**NGROK_HEADERS, "Authorization": f"Bearer {token}"})
            return {"status": r.status_code, "data": safe_json(r)}

    @staticmethod
    async def get_profile(token: str) -> dict:
        url = f"{AuthAPIClient.BASE}/profile/me"
        async with httpx.AsyncClient(follow_redirects=True) as client:
            r = await client.get(url, headers={**NGROK_HEADERS, "Authorization": f"Bearer {token}"})
            return {"status": r.status_code, "data": safe_json(r)}

    @staticmethod
    async def update_profile(token: str, payload: dict) -> dict:
        url = f"{AuthAPIClient.BASE}/profile/me"
        async with httpx.AsyncClient(follow_redirects=True) as client:
            r = await client.patch(url, json=payload, headers={**NGROK_HEADERS, "Authorization": f"Bearer {token}"})
            return {"status": r.status_code, "data": safe_json(r)}

    @staticmethod
    async def upload_meal_photo(token: str, photo_bytes: bytes, filename: str) -> dict:
        url = f"{AuthAPIClient.BASE}/meals/photo"
        async with httpx.AsyncClient(follow_redirects=True) as client:
            files = {"file": (filename, photo_bytes, "image/jpeg")}
            r = await client.post(url, files=files, headers={**NGROK_HEADERS, "Authorization": f"Bearer {token}"})
            return {"status": r.status_code, "data": safe_json(r)}

    @staticmethod
    async def get_meals_day(token: str, date: Optional[str] = None) -> dict:
        url = f"{AuthAPIClient.BASE}/meals/day"
        params = {"date": date} if date else {}
        async with httpx.AsyncClient(follow_redirects=True) as client:
            r = await client.get(url, params=params, headers={**NGROK_HEADERS, "Authorization": f"Bearer {token}"})
            return {"status": r.status_code, "data": safe_json(r)}

    @staticmethod
    async def get_calories_day(token: str, date: Optional[str] = None) -> dict:
        url = f"{AuthAPIClient.BASE}/meals/calories/day"
        params = {"date": date} if date else {}
        async with httpx.AsyncClient(follow_redirects=True) as client:
            r = await client.get(url, params=params, headers={**NGROK_HEADERS, "Authorization": f"Bearer {token}"})
            return {"status": r.status_code, "data": safe_json(r)}

    @staticmethod
    async def get_calories_week(token: str) -> dict:
        url = f"{AuthAPIClient.BASE}/meals/calories/week"
        async with httpx.AsyncClient(follow_redirects=True) as client:
            r = await client.get(url, headers={**NGROK_HEADERS, "Authorization": f"Bearer {token}"})
            return {"status": r.status_code, "data": safe_json(r)}

    @staticmethod
    async def update_meal(token: str, meal_id: int, payload: dict) -> dict:
        url = f"{AuthAPIClient.BASE}/meals/{meal_id}"
        async with httpx.AsyncClient(follow_redirects=True) as client:
            r = await client.patch(url, json=payload, headers={**NGROK_HEADERS, "Authorization": f"Bearer {token}"})
            return {"status": r.status_code, "data": safe_json(r)}

    @staticmethod
    async def delete_meal(token: str, meal_id: int) -> dict:
        url = f"{AuthAPIClient.BASE}/meals/{meal_id}"
        async with httpx.AsyncClient(follow_redirects=True) as client:
            r = await client.delete(url, headers={**NGROK_HEADERS, "Authorization": f"Bearer {token}"})
            return {"status": r.status_code}
