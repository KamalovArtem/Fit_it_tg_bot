# 🏋️ FitIt Telegram Bot

Telegram-бот для приложения подсчёта калорий и составления тренировок.  
Интегрирован с двумя FastAPI-бэкендами команды.

---

## 📁 Структура проекта

```
fitit_bot/
├── bot.py                  # Точка входа
├── config.py               # Настройки (URL бэкендов, токен)
├── .env.example            # Пример переменных окружения
├── requirements.txt
│
├── handlers/               # Обработчики команд и сообщений
│   ├── start.py            # /start, главное меню
│   ├── auth.py             # Вход, регистрация, выход
│   ├── profile.py          # Просмотр и редактирование профиля
│   ├── meals.py            # Дневник питания, калории
│   ├── photo_food.py       # Распознавание еды по фото (Gemini AI)
│   ├── workouts.py         # Тренировки (CRUD)
│   ├── exercises.py        # Упражнения (CRUD + фильтр)
│   ├── diets.py            # Диеты (CRUD)
│   └── favorites.py        # Избранное
│
├── services/               # API-клиенты к бэкендам
│   ├── auth_api.py         # Backend 1: /auth, /profile, /meals
│   └── fitness_api.py      # Backend 2: /exercises, /workouts, /diets, /favorites
│
├── keyboards/
│   └── keyboards.py        # Все клавиатуры (Reply + Inline)
│
├── middlewares/
│   └── auth_middleware.py  # Middleware авторизации (токен в FSM)
│
└── utils/
    ├── states.py           # FSM-состояния всех диалогов
    └── formatters.py       # Форматирование сообщений
```

---

## 🚀 Запуск

### 1. Клонируй репозиторий и перейди в папку

```bash
cd fitit_bot
```

### 2. Установи зависимости

```bash
pip install -r requirements.txt
```

### 3. Создай `.env` из примера

```bash
cp .env.example .env
```

Заполни `.env`:

```env
BOT_TOKEN=токен_от_@BotFather

# Backend 1 (Zeiron) — Auth + Meals
AUTH_BACKEND_URL=http://localhost:8000
# или ngrok URL бэкенда Зейрона

# Backend 2 (Timur) — Fitness
FITNESS_BACKEND_URL=http://localhost:8001
# или URL бэкенда Тимура
```

### 4. Запусти бота

```bash
python bot.py
```

---

## 🔗 Интеграция с бэкендами

### Backend 1 — fit_it_backend (Zeiron)

| Метод | Эндпоинт | Описание |
|-------|----------|----------|
| POST | `/auth/register` | Регистрация |
| POST | `/auth/login` | Вход, получение JWT |
| GET | `/auth/me` | Текущий пользователь |
| GET | `/profile/me` | Просмотр профиля |
| PATCH | `/profile/me` | Редактирование профиля |
| POST | `/meals/photo` | Загрузка фото еды (AI) |
| GET | `/meals/day` | Приёмы пищи за день |
| GET | `/meals/calories/day` | Калории за день |
| GET | `/meals/calories/week` | Калории за неделю |
| PATCH | `/meals/{id}` | Редактирование записи |
| DELETE | `/meals/{id}` | Удаление записи |

### Backend 2 — app_exam (Timur)

| Метод | Эндпоинт | Описание |
|-------|----------|----------|
| GET | `/exercises` | Список упражнений |
| GET | `/exercises/{id}` | Упражнение по ID |
| POST | `/exercises` | Создать упражнение |
| DELETE | `/exercises/{id}` | Удалить упражнение |
| GET | `/workouts` | Список тренировок |
| GET | `/workouts/{id}` | Тренировка по ID |
| POST | `/workouts` | Создать тренировку |
| PATCH | `/workouts/{id}` | Редактировать тренировку |
| DELETE | `/workouts/{id}` | Удалить тренировку |
| GET | `/diets` | Список диет |
| GET | `/diets/{id}` | Диета по ID |
| POST | `/diets` | Создать диету |
| DELETE | `/diets/{id}` | Удалить диету |
| GET | `/favorites` | Избранное |
| POST | `/favorites` | Добавить в избранное |
| DELETE | `/favorites/{id}` | Убрать из избранного |

---

## ✨ Функциональность бота

- 🔐 **Авторизация** — вход и регистрация через email/пароль с JWT
- 👤 **Профиль** — просмотр и редактирование (имя, возраст, вес, рост, цель, ИМТ)
- 📸 **AI-распознавание еды** — отправь фото, Gemini определит блюдо и калории
- 📊 **Дневник питания** — приёмы за день, калории за день и неделю
- 🏋️ **Тренировки** — browse, создание, редактирование, удаление
- 💪 **Упражнения** — фильтрация по группе мышц, полный CRUD
- 🥗 **Диеты** — программы питания от сообщества, создание своих
- ⭐ **Избранное** — сохранение тренировок, упражнений, диет
- 📄 **Пагинация** — навигация по длинным спискам
- ✅ **Подтверждение удалений** — защита от случайного удаления
