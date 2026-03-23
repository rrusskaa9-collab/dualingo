export function StartScreen({ firstName }) {
  const name = firstName ? `, ${firstName}` : "";
  return `
    <div class="card">
      <h2 class="title">Готов${name}?</h2>
      <p class="result-line">Пройди 7 ситуаций и узнай:</p>
      <p class="result-line">— умеешь ли ты говорить "нет"</p>
      <p class="result-line">— склонен ли ты к угождению</p>
      <p class="result-line">— как тебя воспринимают люди</p>
      <button id="startRunBtn" class="btn-primary">Начать</button>
    </div>
  `;
}
