export function ResultScreen({ result }) {
  const consequences = (result.consequences || [])
    .slice(0, 3)
    .map((item) => `<p class="result-line">— ${item}</p>`)
    .join("");
  return `
    <div class="card">
      <h2 class="title">Итог</h2>
      <p class="result-main">${result.behavior_type}</p>
      <p class="result-percent">${result.behavior_percent}%</p>
      <p class="result-line">${result.key_problem}</p>
      ${consequences}
      <p class="result-line">${result.insight}</p>
      <p class="xp-total">Итого XP: ${result.total_xp}</p>
      <button id="shareBtn" class="btn-primary">Поделиться</button>
      <button id="restartBtn" class="btn-secondary">Пройти снова</button>
    </div>
  `;
}
