"""База упражнений для бота-калькулятора расхода калорий.

MET — метаболический эквивалент нагрузки. Значения используются для
приблизительной оценки энергозатрат при физической активности.
"""

from __future__ import annotations

EXERCISES: dict[str, dict[str, object]] = {
    "walking": {
        "title": "Ходьба быстрым шагом",
        "met": 3.8,
        "category": "кардио",
        "description": "Подходит для начинающих, восстановления и ежедневной активности.",
    },
    "running": {
        "title": "Бег",
        "met": 8.3,
        "category": "кардио",
        "description": "Эффективен для развития выносливости и снижения веса.",
    },
    "cycling": {
        "title": "Велотренировка",
        "met": 6.8,
        "category": "кардио",
        "description": "Хороший вариант кардио с умеренной нагрузкой на суставы.",
    },
    "swimming": {
        "title": "Плавание",
        "met": 7.0,
        "category": "кардио",
        "description": "Комплексно нагружает мышцы и развивает дыхательную систему.",
    },
    "strength": {
        "title": "Силовая тренировка",
        "met": 5.0,
        "category": "силовая",
        "description": "Помогает укреплять мышцы и поддерживать обмен веществ.",
    },
    "yoga": {
        "title": "Йога / растяжка",
        "met": 2.5,
        "category": "восстановление",
        "description": "Подходит для гибкости, восстановления и снижения стресса.",
    },
    "jump_rope": {
        "title": "Скакалка",
        "met": 12.3,
        "category": "кардио",
        "description": "Интенсивная кардионагрузка, быстро повышает пульс.",
    },
    "football": {
        "title": "Футбол",
        "met": 7.0,
        "category": "игровой спорт",
        "description": "Сочетает бег, ускорения, координацию и командную активность.",
    },
    "dancing": {
        "title": "Танцы",
        "met": 4.8,
        "category": "кардио",
        "description": "Подходит для поддержания формы и эмоциональной разгрузки.",
    },
    "hiking": {
        "title": "Поход / активная прогулка",
        "met": 6.0,
        "category": "кардио",
        "description": "Длительная аэробная нагрузка на свежем воздухе.",
    },
    "rowing": {
        "title": "Гребной тренажёр",
        "met": 7.0,
        "category": "кардио + силовая",
        "description": "Развивает выносливость и включает мышцы спины, рук и ног.",
    },
    "elliptical": {
        "title": "Эллиптический тренажёр",
        "met": 5.0,
        "category": "кардио",
        "description": "Умеренная нагрузка для кардио без сильного ударного воздействия.",
    },
}


def get_exercise_by_title(title: str) -> tuple[str, dict[str, object]] | None:
    """Возвращает упражнение по русскому названию из кнопки Telegram."""
    normalized = title.strip().lower()
    for key, data in EXERCISES.items():
        if str(data["title"]).lower() == normalized:
            return key, data
    return None


def format_exercise_list() -> str:
    """Формирует список упражнений для сообщения пользователю."""
    lines = ["📋 Доступные упражнения:"]
    for number, data in enumerate(EXERCISES.values(), start=1):
        lines.append(
            f"{number}. {data['title']} — MET {data['met']}, категория: {data['category']}"
        )
    return "\n".join(lines)
