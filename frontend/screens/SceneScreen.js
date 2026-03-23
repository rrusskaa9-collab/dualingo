export function SceneScreen({ sceneText, answerValue, isSubmitting }) {
  const answer = answerValue || "";
  const chars = answer.length;
  return `
    <div class="card">
      <h2 class="title">Ситуация</h2>
      <p class="scene-text">${sceneText}</p>
      <textarea id="answerInput" class="answer-input" maxlength="300" placeholder="Напиши, как ответишь...">${answer}</textarea>
      <p class="muted">${chars}/300</p>
      <button id="submitAnswerBtn" class="btn-primary" ${isSubmitting ? "disabled" : ""}>
        ${isSubmitting ? "Отправляем..." : "Ответить"}
      </button>
    </div>
  `;
}
