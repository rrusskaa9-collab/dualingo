from typing import Dict, Any


TYPE_LABELS = {
    "people_pleasing": "Удобный человек",
    "assertiveness": "Уверенный коммуникатор",
    "avoidance": "Избегающий конфликтов",
}

PROBLEM_HINT = {
    "people_pleasing": "Ты часто ставишь чужой комфорт выше своего.",
    "assertiveness": "Иногда тон может звучать слишком жестко — держи баланс.",
    "avoidance": "Сложные разговоры откладываются, и напряжение накапливается.",
}

INSIGHT_HINT = {
    "people_pleasing": "Короткое и спокойное \"нет\" уже защищает твои границы.",
    "assertiveness": "Ясность + уважение = сильная позиция без конфликта.",
    "avoidance": "Чем раньше ты обозначаешь границу, тем проще диалог.",
}

CONSEQUENCES = {
    "people_pleasing": ["На тебя легче давить", "Ты берешь лишнее", "Быстрее устаешь"],
    "assertiveness": ["Тебя слышат яснее", "Границы понятнее", "Меньше скрытого напряжения"],
    "avoidance": ["Вопросы копятся", "Конфликт тянется дольше", "Растет внутренний стресс"],
}


def build_result(category_scores: Dict[str, int], total_xp: int) -> Dict[str, Any]:
    dominant = max(category_scores, key=category_scores.get)
    total_points = sum(category_scores.values())
    dominant_points = category_scores.get(dominant, 0)
    percent = int(round((dominant_points / total_points) * 100)) if total_points > 0 else 0
    return {
        "behavior_type": TYPE_LABELS[dominant],
        "key_problem": PROBLEM_HINT[dominant],
        "insight": INSIGHT_HINT[dominant],
        "dominant_category": dominant,
        "total_xp": total_xp,
        "behavior_percent": percent,
        "consequences": CONSEQUENCES[dominant],
    }

