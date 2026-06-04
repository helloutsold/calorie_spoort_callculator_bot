"""Клавиатуры Telegram-бота."""

from __future__ import annotations

from telebot import types

from exercises import EXERCISES
from recommendations import GOALS


def main_menu_keyboard() -> types.ReplyKeyboardMarkup:
    keyboard = types.ReplyKeyboardMarkup(resize_keyboard=True)
    keyboard.row("🔥 Рассчитать тренировку")
    keyboard.row("📋 Упражнения", "📊 История")
    keyboard.row("🎯 Рекомендации", "ℹ️ Помощь")
    return keyboard


def goals_keyboard() -> types.ReplyKeyboardMarkup:
    keyboard = types.ReplyKeyboardMarkup(resize_keyboard=True, one_time_keyboard=True)
    for goal_title in GOALS.values():
        keyboard.add(goal_title)
    keyboard.add("⬅️ Назад")
    return keyboard


def exercises_keyboard() -> types.ReplyKeyboardMarkup:
    keyboard = types.ReplyKeyboardMarkup(resize_keyboard=True, one_time_keyboard=True)
    titles = [str(data["title"]) for data in EXERCISES.values()]
    for i in range(0, len(titles), 2):
        keyboard.row(*titles[i : i + 2])
    keyboard.add("⬅️ Назад")
    return keyboard
