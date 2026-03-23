import { ProgressBar } from "./components/ProgressBar.js";
import { XPBar } from "./components/XPBar.js";
import { StartScreen } from "./screens/StartScreen.js";
import { SceneScreen } from "./screens/SceneScreen.js";
import { FeedbackScreen } from "./screens/FeedbackScreen.js";
import { ResultScreen } from "./screens/ResultScreen.js";

const API_BASE = window.APP_CONFIG?.apiBase || "http://127.0.0.1:8000";
const APP_LINK = window.APP_CONFIG?.appLink || "https://vk.com/app0000000";
const vkBridge = window.vkBridge;

const state = {
  status: "boot",
  vkReady: false,
  userId: null,
  firstName: "",
  scene: null,
  progress: { current: 0, total: 7 },
  xp: 0,
  level: 1,
  streakDays: 1,
  answerDraft: "",
  feedback: "",
  xpGained: 0,
  isSubmitting: false,
  result: null,
  error: "",
};

const appRoot = document.getElementById("app");

function render() {
  if (!appRoot) return;

  const top = XPBar({ xp: state.xp, level: state.level, streakDays: state.streakDays });
  const progress = ProgressBar({ current: state.progress.current, total: state.progress.total });

  let content = "";
  if (state.status === "boot") {
    content = `<div class="card"><p>Подключаем VK...</p></div>`;
  } else if (state.status === "start") {
    content = StartScreen({ firstName: state.firstName });
  } else if (state.status === "loading") {
    content = `<div class="card"><p>Загружаем сессию...</p></div>`;
  } else if (state.status === "scene") {
    content = SceneScreen({
      sceneText: state.scene?.text || "",
      answerValue: state.answerDraft,
      isSubmitting: state.isSubmitting,
    });
  } else if (state.status === "feedback") {
    content = FeedbackScreen({ feedback: state.feedback, xpGained: state.xpGained });
  } else if (state.status === "result") {
    content = ResultScreen({ result: state.result });
  } else if (state.status === "error") {
    content = `
      <div class="card">
        <h2 class="title">Ошибка</h2>
        <p>${state.error}</p>
        <button id="retryBtn" class="btn-primary">Повторить</button>
      </div>
    `;
  }

  appRoot.innerHTML = `
    <div class="layout">
      ${state.status === "start" || state.status === "boot" ? "" : top}
      ${state.status === "result" || state.status === "scene" || state.status === "feedback" ? progress : ""}
      ${content}
    </div>
  `;

  if (state.status === "scene") {
    queueMicrotask(() => {
      const input = document.getElementById("answerInput");
      if (input) input.focus();
    });
  }
  bindEvents();
}

async function api(path, options = {}) {
  const res = await fetch(`${API_BASE}${path}`, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  if (!res.ok) {
    const text = await res.text();
    throw new Error(text || `HTTP ${res.status}`);
  }
  return res.json();
}

async function startSession() {
  state.status = "loading";
  render();
  try {
    const data = await api("/session/start", {
      method: "POST",
      body: JSON.stringify({
        user_id: state.userId,
        restart: false,
      }),
    });
    state.scene = data.scene;
    state.progress = data.progress;
    state.xp = data.xp;
    state.level = data.level;
    state.streakDays = data.streak_days;
    state.answerDraft = "";
    state.result = null;
    state.error = "";
    if (data.done) {
      state.result = data.result;
      state.status = "result";
    } else {
      state.status = "scene";
    }
    render();
  } catch (err) {
    state.status = "error";
    state.error = `Не удалось начать сессию: ${err.message}`;
    render();
  }
}

async function restartSession() {
  state.status = "loading";
  render();
  try {
    const data = await api("/session/start", {
      method: "POST",
      body: JSON.stringify({
        user_id: state.userId,
        restart: true,
      }),
    });
    state.scene = data.scene;
    state.progress = data.progress;
    state.xp = data.xp;
    state.level = data.level;
    state.streakDays = data.streak_days;
    state.answerDraft = "";
    state.result = null;
    state.error = "";
    state.status = "scene";
    render();
  } catch (err) {
    state.status = "error";
    state.error = `Не удалось перезапустить сессию: ${err.message}`;
    render();
  }
}

async function submitAnswer() {
  if (state.isSubmitting) return;
  const input = document.getElementById("answerInput");
  const answer = (input?.value || "").trim().slice(0, 300);
  if (!answer) return;

  state.answerDraft = answer;
  state.isSubmitting = true;
  render();
  try {
    const data = await api("/session/answer", {
      method: "POST",
      body: JSON.stringify({
        user_id: state.userId,
        answer,
      }),
    });

    state.feedback = data.feedback || "";
    state.xpGained = data.xp_gained || 0;
    state.xp = data.total_xp || state.xp;
    state.level = data.level || state.level;
    state.streakDays = data.streak_days || state.streakDays;
    state.progress = data.progress || state.progress;

    if (data.done) {
      state.result = data.result;
      state.status = "result";
    } else {
      state.scene = data.next_scene;
      state.status = "feedback";
    }
    state.answerDraft = "";
    state.isSubmitting = false;
    render();
  } catch (err) {
    state.isSubmitting = false;
    state.status = "error";
    state.error = `Не удалось отправить ответ: ${err.message}`;
    render();
  }
}

function nextScene() {
  state.status = "scene";
  render();
}

async function shareResult() {
  if (!state.result) return;
  const text = `Я прошёл тест и оказался: ${state.result.behavior_type}\n\nПроверь себя: ${APP_LINK}`;
  const shareLink = `https://vk.com/share.php?comment=${encodeURIComponent(text)}&url=${encodeURIComponent(APP_LINK)}`;
  if (vkBridge) {
    await vkBridge.send("VKWebAppShare", { link: shareLink });
    return;
  }
  window.open(shareLink, "_blank");
}

async function initVkAndUser() {
  try {
    if (vkBridge) {
      await vkBridge.send("VKWebAppInit");
      const user = await vkBridge.send("VKWebAppGetUserInfo");
      state.userId = user.id;
      state.firstName = user.first_name || "";
      state.vkReady = true;
    } else {
      state.userId = Number(window.APP_CONFIG?.debugUserId || 1);
      state.firstName = "Player";
    }
    state.status = "start";
    render();
  } catch (err) {
    state.status = "error";
    state.error = `Ошибка VK init: ${err.message}`;
    render();
  }
}

function bindEvents() {
  const submitBtn = document.getElementById("submitAnswerBtn");
  const nextBtn = document.getElementById("nextSceneBtn");
  const retryBtn = document.getElementById("retryBtn");
  const restartBtn = document.getElementById("restartBtn");
  const startRunBtn = document.getElementById("startRunBtn");
  const shareBtn = document.getElementById("shareBtn");

  if (submitBtn) submitBtn.addEventListener("click", submitAnswer);
  if (nextBtn) nextBtn.addEventListener("click", nextScene);
  if (retryBtn) retryBtn.addEventListener("click", initVkAndUser);
  if (restartBtn) restartBtn.addEventListener("click", restartSession);
  if (startRunBtn) startRunBtn.addEventListener("click", startSession);
  if (shareBtn) shareBtn.addEventListener("click", shareResult);
}

initVkAndUser();
