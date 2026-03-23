from typing import Dict


def level_from_xp(xp: int) -> int:
    return (xp // 100) + 1


def apply_score_delta(current: Dict[str, int], delta: Dict[str, int]) -> Dict[str, int]:
    updated = current.copy()
    for key in ("people_pleasing", "assertiveness", "avoidance"):
        updated[key] = updated.get(key, 0) + int(delta.get(key, 0))
    return updated

