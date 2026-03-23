from datetime import date
import json
from threading import Lock
from typing import Dict, Any

from db import get_connection, init_db
from scenes import SCENES
from scoring import level_from_xp


_STATE_LOCK = Lock()


def _default_state(user_id: int) -> Dict[str, Any]:
    return {
        "user_id": user_id,
        "scene_index": 0,
        "total_scenes": len(SCENES),
        "xp": 0,
        "level": 1,
        "category_scores": {
            "people_pleasing": 0,
            "assertiveness": 0,
            "avoidance": 0,
        },
        "streak_days": 1,
        "last_active_date": date.today().isoformat(),
        "history": [],
    }


def _row_to_session(row: Any) -> Dict[str, Any]:
    return {
        "user_id": row["user_id"],
        "scene_index": row["scene_index"],
        "total_scenes": row["total_scenes"],
        "xp": row["xp"],
        "level": row["level"],
        "category_scores": {
            "people_pleasing": row["people_pleasing"],
            "assertiveness": row["assertiveness"],
            "avoidance": row["avoidance"],
        },
        "streak_days": row["streak_days"],
        "last_active_date": row["last_active_date"],
        "history": json.loads(row["history_json"] or "[]"),
    }


def _save_session(session: Dict[str, Any]) -> None:
    init_db()
    conn = get_connection()
    try:
        conn.execute(
            """
            INSERT INTO user_sessions (
                user_id, scene_index, total_scenes, xp, level,
                people_pleasing, assertiveness, avoidance,
                streak_days, last_active_date, history_json
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(user_id) DO UPDATE SET
                scene_index=excluded.scene_index,
                total_scenes=excluded.total_scenes,
                xp=excluded.xp,
                level=excluded.level,
                people_pleasing=excluded.people_pleasing,
                assertiveness=excluded.assertiveness,
                avoidance=excluded.avoidance,
                streak_days=excluded.streak_days,
                last_active_date=excluded.last_active_date,
                history_json=excluded.history_json
            """,
            (
                session["user_id"],
                session["scene_index"],
                session["total_scenes"],
                session["xp"],
                session["level"],
                session["category_scores"]["people_pleasing"],
                session["category_scores"]["assertiveness"],
                session["category_scores"]["avoidance"],
                session["streak_days"],
                session["last_active_date"],
                json.dumps(session["history"], ensure_ascii=False),
            ),
        )
        conn.commit()
    finally:
        conn.close()


def _load_session(user_id: int) -> Dict[str, Any] | None:
    init_db()
    conn = get_connection()
    try:
        row = conn.execute("SELECT * FROM user_sessions WHERE user_id = ?", (user_id,)).fetchone()
        if not row:
            return None
        return _row_to_session(row)
    finally:
        conn.close()


def _days_between(iso_a: str, iso_b: str) -> int:
    a = date.fromisoformat(iso_a)
    b = date.fromisoformat(iso_b)
    return abs((b - a).days)


def _refresh_streak(session: Dict[str, Any]) -> None:
    today = date.today().isoformat()
    last_active = session.get("last_active_date", today)
    diff = _days_between(last_active, today)
    if diff == 1:
        session["streak_days"] += 1
    elif diff > 1:
        session["streak_days"] = 1
    session["last_active_date"] = today


def get_or_create_user_session(user_id: int, restart: bool = False) -> Dict[str, Any]:
    with _STATE_LOCK:
        session = _load_session(user_id)
        if session is None:
            session = _default_state(user_id)
            _save_session(session)
            return session

        _refresh_streak(session)
        if restart:
            streak_days = session["streak_days"]
            last_active_date = session["last_active_date"]
            session = _default_state(user_id)
            session["streak_days"] = streak_days
            session["last_active_date"] = last_active_date

        _save_session(session)
        return session


def get_user_session(user_id: int) -> Dict[str, Any]:
    session = _load_session(user_id)
    if session is None:
        raise KeyError("Session not found")
    return session


def refresh_level(session: Dict[str, Any]) -> None:
    session["level"] = level_from_xp(session["xp"])


def persist_user_session(session: Dict[str, Any]) -> None:
    with _STATE_LOCK:
        _save_session(session)

