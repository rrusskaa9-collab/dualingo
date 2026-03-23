export function XPBar({ xp, level, streakDays }) {
  const inLevelXp = xp % 100;
  const percent = Math.min(100, inLevelXp);
  return `
    <div class="top-stats">
      <div class="badge">LVL ${level}</div>
      <div class="xp-track">
        <div class="xp-fill" style="width:${percent}%"></div>
      </div>
      <div class="badge">XP ${xp}</div>
      <div class="badge">🔥 ${streakDays}</div>
    </div>
  `;
}
