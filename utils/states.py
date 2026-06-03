"""
FSM States для всех диалогов бота
"""

from aiogram.fsm.state import State, StatesGroup


class AuthStates(StatesGroup):
    # Вход
    waiting_email_login = State()
    waiting_password_login = State()
    # Регистрация
    waiting_email_register = State()
    waiting_password_register = State()
    waiting_password_confirm = State()


class ProfileStates(StatesGroup):
    editing_name = State()
    editing_age = State()
    editing_weight = State()
    editing_height = State()
    editing_goal = State()


class WorkoutStates(StatesGroup):
    waiting_name = State()
    waiting_description = State()
    waiting_difficulty = State()
    waiting_duration = State()
    # Редактирование
    editing_field = State()
    editing_value = State()


class ExerciseStates(StatesGroup):
    waiting_name = State()
    waiting_description = State()
    waiting_muscle_group = State()
    waiting_difficulty = State()
    waiting_sets = State()
    waiting_reps = State()


class DietStates(StatesGroup):
    waiting_name = State()
    waiting_description = State()
    waiting_calories = State()
    waiting_protein = State()
    waiting_fats = State()
    waiting_carbs = State()


class MealStates(StatesGroup):
    waiting_food_name = State()
    waiting_calories = State()
    waiting_weight = State()
    # Редактирование
    editing_meal_id = State()
    editing_field = State()


class PhotoFoodStates(StatesGroup):
    waiting_photo = State()
    confirming_result = State()
    correcting_name = State()
