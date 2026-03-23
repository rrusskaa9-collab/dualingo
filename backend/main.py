from typing import Dict, Any

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from analyzer import analyze_answer
from db import get_connection, init_db
from rate_limit import allow_request
from result import build_result
from scenes import SCENES
from scoring import apply_score_delta
from state import get_or_create_user_session, get_user_session, persist_user_session, refresh_level


app = FastAPI(title="Soft Skills Duolingo MVP")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class AnswerRequest(BaseModel):
    user_id: int
    answer: str = Field(min_length=1, max_length=300)


class StartSessionRequest(BaseModel):
    user_id: int
    restart: bool = False


@app.get("/health")
def health() -> Dict[str, str]:
    return {"status": "ok"}


@app.get("/readiness")
def readiness() -> Dict[str, str]:
    conn = get_connection()
    try:
        conn.execute("SELECT 1")
    finally:
        conn.close()
    return {"status": "ready"}


@app.on_event("startup")
def on_startup() -> None:
    init_db()


@app.post("/session/start")
def start_session(payload: StartSessionRequest, request: Request) -> Dict[str, Any]:
    key = f"{request.client.host if request.client else 'unknown'}:{payload.user_id}:start"
    if not allow_request(key):
        raise HTTPException(status_code=429, detail="Too many requests")
    session = get_or_create_user_session(payload.user_id, restart=payload.restart)
    idx = session["scene_index"]
    done = idx >= len(SCENES)
    current_scene = None if done else SCENES[idx]
    progress_current = min(idx + 1, len(SCENES))
    return {
        "user_id": payload.user_id,
        "done": done,
        "scene": current_scene,
        "progress": {"current": progress_current, "total": len(SCENES)},
        "xp": session["xp"],
        "level": session["level"],
        "streak_days": session["streak_days"],
        "result": build_result(session["category_scores"], session["xp"]) if done else None,
    }


@app.post("/session/answer")
def submit_answer(payload: AnswerRequest, request: Request) -> Dict[str, Any]:
    key = f"{request.client.host if request.client else 'unknown'}:{payload.user_id}:answer"
    if not allow_request(key):
        raise HTTPException(status_code=429, detail="Too many requests")
    try:
        session = get_user_session(payload.user_id)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    idx = session["scene_index"]
    if idx >= len(SCENES):
        return {"done": True, "result": build_result(session["category_scores"], session["xp"])}

    scene = SCENES[idx]
    analysis = analyze_answer(scene["text"], payload.answer)

    session["category_scores"] = apply_score_delta(session["category_scores"], analysis["score_delta"])
    session["xp"] += analysis["xp"]
    refresh_level(session)
    session["history"].append(
        {
            "scene_id": scene["id"],
            "scene_text": scene["text"],
            "answer": payload.answer,
            "analysis": analysis,
        }
    )

    session["scene_index"] += 1
    persist_user_session(session)
    done = session["scene_index"] >= len(SCENES)

    next_scene = None if done else SCENES[session["scene_index"]]
    progress_current = min(session["scene_index"] + 1, len(SCENES))

    return {
        "done": done,
        "feedback": analysis["explanation"],
        "category": analysis["category"],
        "xp_gained": analysis["xp"],
        "total_xp": session["xp"],
        "level": session["level"],
        "streak_days": session["streak_days"],
        "progress": {"current": progress_current, "total": len(SCENES)},
        "next_scene": next_scene,
        "result": build_result(session["category_scores"], session["xp"]) if done else None,
    }


@app.get("/session/{user_id}/result")
def get_result(user_id: int) -> Dict[str, Any]:
    try:
        session = get_user_session(user_id)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return build_result(session["category_scores"], session["xp"])

