"""Telegram-бот: калькулятор расхода калорий при занятиях спортом.

Запуск:
    1. Создайте бота через @BotFather и получите токен.
    2. Установите зависимости: pip install -r requirements.txt
    3. Передайте токен через переменную окружения BOT_TOKEN
       или создайте файл .env с содержимым BOT_TOKEN=ваш_токен
    4. Запустите: python bot.py
"""

from __future__ import annotations

import os
from pathlib import Path

import telebot
from telebot.types import Message

from calculator import calculate_calories, parse_positive_float, validate_duration, validate_weight
from database import clear_user_history, get_user_history, get_user_total, init_db, save_calculation
from exercises import EXERCISES, format_exercise_list, get_exercise_by_title
from keyboards import exercises_keyboard, goals_keyboard, main_menu_keyboard
from recommendations import GOALS, get_goal_key, recommend_by_goal, safety_note

Session = dict[str, object]
sessions: dict[int, Session] = {}


def load_token() -> str:
    """Загружает токен из переменной окружения или файла .env."""
    token = os.getenv("BOT_TOKEN")
    if token:
        return token.strip()

    env_file = Path(__file__).with_name(".env")
    if env_file.exists():
        for line in env_file.read_text(encoding="utf-8").splitlines():
            if line.strip().startswith("BOT_TOKEN="):
                return line.split("=", 1)[1].strip()

    raise RuntimeError(
        "Не найден BOT_TOKEN. Укажите токен в переменной окружения "
        "или создайте файл .env по примеру .env.example."
    )


bot = telebot.TeleBot(load_token(), parse_mode="HTML")


def reset_session(user_id: int) -> None:
    sessions.pop(user_id, None)


def start_calculation(message: Message) -> None:
    sessions[message.chat.id] = {"step": "goal"}
    bot.send_message(
        message.chat.id,
        "Выберите вашу цель тренировок:",
        reply_markup=goals_keyboard(),
    )


@bot.message_handler(commands=["start"])
def handle_start(message: Message) -> None:
    reset_session(message.chat.id)
    username = message.from_user.username if message.from_user else None
    greeting = (
        "👋 Привет! Я бот-калькулятор расхода калорий при занятиях спортом.\n\n"
        "Я могу рассчитать примерный расход калорий за тренировку, "
        "показать базу упражнений, сохранить историю и дать рекомендацию по цели.\n\n"
        "Нажмите «🔥 Рассчитать тренировку», чтобы начать."
    )
    if username:
        greeting = f"👋 Привет, @{username}!\n\n" + greeting.split("\n\n", 1)[1]
    bot.send_message(message.chat.id, greeting, reply_markup=main_menu_keyboard())


@bot.message_handler(commands=["help"])
def handle_help(message: Message) -> None:
    bot.send_message(
        message.chat.id,
        "ℹ️ Команды и функции:\n"
        "• /start — открыть главное меню;\n"
        "• /help — помощь;\n"
        "• /exercises — список упражнений;\n"
        "• /history — последние расчёты;\n"
        "• /clear — очистить историю.\n\n"
        "Для расчёта нужно выбрать цель, упражнение, указать вес и длительность тренировки.",
        reply_markup=main_menu_keyboard(),
    )


@bot.message_handler(commands=["exercises"])
def handle_exercises_command(message: Message) -> None:
    bot.send_message(message.chat.id, format_exercise_list(), reply_markup=main_menu_keyboard())


@bot.message_handler(commands=["history"])
def handle_history_command(message: Message) -> None:
    send_history(message)


@bot.message_handler(commands=["clear"])
def handle_clear_command(message: Message) -> None:
    clear_user_history(message.chat.id)
    bot.send_message(message.chat.id, "🧹 История расчётов очищена.", reply_markup=main_menu_keyboard())


@bot.message_handler(func=lambda message: True)
def handle_text(message: Message) -> None:
    text = (message.text or "").strip()
    user_id = message.chat.id

    if text == "⬅️ Назад":
        reset_session(user_id)
        bot.send_message(user_id, "Вы вернулись в главное меню.", reply_markup=main_menu_keyboard())
        return

    if text == "🔥 Рассчитать тренировку":
        start_calculation(message)
        return

    if text == "📋 Упражнения":
        bot.send_message(user_id, format_exercise_list(), reply_markup=main_menu_keyboard())
        return

    if text == "📊 История":
        send_history(message)
        return

    if text == "🎯 Рекомендации":
        bot.send_message(
            user_id,
            "Выберите цель, чтобы получить рекомендацию:",
            reply_markup=goals_keyboard(),
        )
        sessions[user_id] = {"step": "recommendation_goal"}
        return

    if text == "ℹ️ Помощь":
        handle_help(message)
        return

    session = sessions.get(user_id)
    if not session:
        bot.send_message(
            user_id,
            "Я не понял сообщение. Выберите действие в меню или нажмите /help.",
            reply_markup=main_menu_keyboard(),
        )
        return

    step = session.get("step")
    if step == "goal":
        handle_goal_step(message, text, session)
    elif step == "exercise":
        handle_exercise_step(message, text, session)
    elif step == "weight":
        handle_weight_step(message, text, session)
    elif step == "duration":
        handle_duration_step(message, text, session)
    elif step == "recommendation_goal":
        goal_key = get_goal_key(text)
        if not goal_key:
            bot.send_message(user_id, "Пожалуйста, выберите цель из кнопок.", reply_markup=goals_keyboard())
            return
        reset_session(user_id)
        bot.send_message(
            user_id,
            f"🎯 <b>{GOALS[goal_key]}</b>\n\n{recommend_by_goal(goal_key)}{safety_note()}",
            reply_markup=main_menu_keyboard(),
        )
    else:
        reset_session(user_id)
        bot.send_message(user_id, "Сценарий сброшен. Начните заново.", reply_markup=main_menu_keyboard())


def handle_goal_step(message: Message, text: str, session: Session) -> None:
    goal_key = get_goal_key(text)
    if not goal_key:
        bot.send_message(message.chat.id, "Пожалуйста, выберите цель из кнопок.", reply_markup=goals_keyboard())
        return

    session["goal"] = goal_key
    session["step"] = "exercise"
    bot.send_message(
        message.chat.id,
        "Выберите вид тренировки:",
        reply_markup=exercises_keyboard(),
    )


def handle_exercise_step(message: Message, text: str, session: Session) -> None:
    exercise = get_exercise_by_title(text)
    if not exercise:
        bot.send_message(message.chat.id, "Пожалуйста, выберите упражнение из списка.", reply_markup=exercises_keyboard())
        return

    exercise_key, exercise_data = exercise
    session["exercise_key"] = exercise_key
    session["exercise_title"] = exercise_data["title"]
    session["met"] = exercise_data["met"]
    session["step"] = "weight"
    bot.send_message(
        message.chat.id,
        "Введите ваш вес в килограммах, например: 70",
        reply_markup=telebot.types.ReplyKeyboardRemove(),
    )


def handle_weight_step(message: Message, text: str, session: Session) -> None:
    try:
        weight = parse_positive_float(text, "вес")
        validate_weight(weight)
    except ValueError as error:
        bot.send_message(message.chat.id, f"❌ {error}\nВведите вес ещё раз, например: 70")
        return

    session["weight_kg"] = weight
    session["step"] = "duration"
    bot.send_message(message.chat.id, "Введите длительность тренировки в минутах, например: 45")


def handle_duration_step(message: Message, text: str, session: Session) -> None:
    try:
        duration = parse_positive_float(text, "длительность")
        validate_duration(duration)
        calories = calculate_calories(
            weight_kg=float(session["weight_kg"]),
            duration_min=duration,
            met=float(session["met"]),
        )
    except ValueError as error:
        bot.send_message(message.chat.id, f"❌ {error}\nВведите длительность ещё раз, например: 45")
        return

    user = message.from_user
    username = user.username if user else None
    goal = str(session["goal"])
    exercise_key = str(session["exercise_key"])
    exercise_title = str(session["exercise_title"])
    weight_kg = float(session["weight_kg"])
    met = float(session["met"])

    save_calculation(
        user_id=message.chat.id,
        username=username,
        goal=goal,
        exercise_key=exercise_key,
        exercise_title=exercise_title,
        weight_kg=weight_kg,
        duration_min=duration,
        met=met,
        calories=calories,
    )

    result = (
        "✅ <b>Расчёт готов</b>\n\n"
        f"🏃 Упражнение: <b>{exercise_title}</b>\n"
        f"🎯 Цель: <b>{GOALS.get(goal, goal)}</b>\n"
        f"⚖️ Вес: <b>{weight_kg:g} кг</b>\n"
        f"⏱️ Длительность: <b>{duration:g} мин</b>\n"
        f"📌 MET: <b>{met:g}</b>\n"
        f"🔥 Расход: <b>{calories:.1f} ккал</b>\n\n"
        f"{recommend_by_goal(goal, calories)}"
        f"{safety_note()}"
    )

    reset_session(message.chat.id)
    bot.send_message(message.chat.id, result, reply_markup=main_menu_keyboard())


def send_history(message: Message) -> None:
    rows = get_user_history(message.chat.id, limit=5)
    total = get_user_total(message.chat.id)

    if not rows:
        bot.send_message(
            message.chat.id,
            "История пока пустая. Сначала выполните расчёт тренировки.",
            reply_markup=main_menu_keyboard(),
        )
        return

    lines = ["📊 <b>Последние расчёты</b>"]
    for row in rows:
        lines.append(
            "\n"
            f"• {row['exercise_title']} — {row['duration_min']:g} мин, "
            f"{row['weight_kg']:g} кг, {row['calories']:.1f} ккал\n"
            f"  Дата: {row['created_at']}"
        )

    lines.append(
        f"\nВсего расчётов: <b>{total['count_items']}</b>\n"
        f"Суммарный расход: <b>{float(total['total_calories']):.1f} ккал</b>"
    )
    bot.send_message(message.chat.id, "\n".join(lines), reply_markup=main_menu_keyboard())


if __name__ == "__main__":
    init_db()
    print("Бот запущен. Для остановки нажмите Ctrl+C.")
    bot.infinity_polling(skip_pending=True)
