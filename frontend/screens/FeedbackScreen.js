export function FeedbackScreen({ feedback, xpGained }) {
  return `
    <div class="card">
      <h2 class="title">Инсайт</h2>
      <p class="feedback-text">${feedback}</p>
      <p class="xp-gain">+${xpGained} XP</p>
      <button id="nextSceneBtn" class="btn-primary">Дальше</button>
    </div>
  `;
}
