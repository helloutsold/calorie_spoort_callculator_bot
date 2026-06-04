"""Расчёт расхода калорий при занятиях спортом."""

from __future__ import annotations


def calculate_calories(weight_kg: float, duration_min: float, met: float) -> float:
    """Рассчитывает расход калорий по формуле MET.

    Формула:
        kcal = MET * 3.5 * weight_kg / 200 * duration_min

    Args:
        weight_kg: масса пользователя в килограммах.
        duration_min: длительность тренировки в минутах.
        met: метаболический эквивалент упражнения.

    Returns:
        Расход калорий, округлённый до 1 знака.

    Raises:
        ValueError: если входные значения выходят за допустимые пределы.
    """
    validate_weight(weight_kg)
    validate_duration(duration_min)

    if met <= 0:
        raise ValueError("MET должен быть положительным числом.")

    calories = met * 3.5 * weight_kg / 200 * duration_min
    return round(calories, 1)


def validate_weight(weight_kg: float) -> None:
    """Проверяет корректность массы пользователя."""
    if weight_kg < 30 or weight_kg > 250:
        raise ValueError("Вес должен быть в диапазоне от 30 до 250 кг.")


def validate_duration(duration_min: float) -> None:
    """Проверяет корректность длительности тренировки."""
    if duration_min < 1 or duration_min > 600:
        raise ValueError("Длительность должна быть в диапазоне от 1 до 600 минут.")


def parse_positive_float(value: str, field_name: str) -> float:
    """Безопасно преобразует текст пользователя в число."""
    prepared = value.replace(",", ".").strip()
    try:
        number = float(prepared)
    except ValueError as exc:
        raise ValueError(f"Поле «{field_name}» должно быть числом.") from exc

    if number <= 0:
        raise ValueError(f"Поле «{field_name}» должно быть больше нуля.")

    return number
