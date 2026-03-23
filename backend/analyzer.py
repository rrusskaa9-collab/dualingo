import json
import os
from typing import Dict, Any

from openai import OpenAI


SYSTEM_PROMPT = (
    "Ты анализатор коротких ответов в тренажере личных границ. "
    "Анализируй только текст пользователя. Не давай лекций. "
    "Верни строго JSON формата: "
    "{"
    "\"category\":\"people_pleasing|assertiveness|avoidance\","
    "\"explanation\":\"1-2 коротких предложения\","
    "\"score_delta\":{"
    "\"people_pleasing\":0-2,"
    "\"assertiveness\":0-2,"
    "\"avoidance\":0-2"
    "},"
    "\"xp\":5-15"
    "}."
)


def _clamp_scores(data: Dict[str, Any]) -> Dict[str, Any]:
    category = data.get("category", "avoidance")
    if category not in ("people_pleasing", "assertiveness", "avoidance"):
        category = "avoidance"

    score_delta = data.get("score_delta", {})
    safe_delta = {
        "people_pleasing": max(0, min(2, int(score_delta.get("people_pleasing", 0)))),
        "assertiveness": max(0, min(2, int(score_delta.get("assertiveness", 0)))),
        "avoidance": max(0, min(2, int(score_delta.get("avoidance", 0)))),
    }

    xp = max(5, min(15, int(data.get("xp", 8))))
    explanation = str(data.get("explanation", "Короткий и нейтральный ответ."))

    return {
        "category": category,
        "explanation": explanation,
        "score_delta": safe_delta,
        "xp": xp,
    }


def _fallback_analysis(user_text: str) -> Dict[str, Any]:
    text = user_text.lower()
    if any(x in text for x in ("нет", "мне не подходит", "не смогу", "давай позже")):
        return {
            "category": "assertiveness",
            "explanation": "Ты обозначил границу прямо и без лишних оправданий. Это усиливает уверенность.",
            "score_delta": {"people_pleasing": 0, "assertiveness": 2, "avoidance": 0},
            "xp": 12,
        }
    if any(x in text for x in ("как скажешь", "ладно", "хорошо, останусь", "без проблем")):
        return {
            "category": "people_pleasing",
            "explanation": "Похоже, ты согласился скорее ради комфорта другого человека.",
            "score_delta": {"people_pleasing": 2, "assertiveness": 0, "avoidance": 0},
            "xp": 8,
        }
    return {
        "category": "avoidance",
        "explanation": "Ответ звучит осторожно и немного уходит от прямой позиции.",
        "score_delta": {"people_pleasing": 0, "assertiveness": 0, "avoidance": 2},
        "xp": 7,
    }


def analyze_answer(scene_text: str, user_text: str) -> Dict[str, Any]:
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        return _fallback_analysis(user_text)

    client = OpenAI(api_key=api_key)
    user_prompt = (
        f"Ситуация: {scene_text}\n"
        f"Ответ пользователя: {user_text}\n"
        "Верни только JSON."
    )

    try:
        response = client.responses.create(
            model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
            input=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt},
            ],
            temperature=0.3,
        )
        raw = response.output_text.strip()
        parsed = json.loads(raw)
        return _clamp_scores(parsed)
    except Exception:
        return _fallback_analysis(user_text)

