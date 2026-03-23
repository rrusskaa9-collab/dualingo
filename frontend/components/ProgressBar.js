export function ProgressBar({ current, total }) {
  const safeTotal = Math.max(1, total || 1);
  const percent = Math.min(100, Math.round(((current || 0) / safeTotal) * 100));
  return `
    <div class="progress-wrap">
      <div class="progress-label">${current}/${total}</div>
      <div class="progress-track">
        <div class="progress-fill" style="width:${percent}%"></div>
      </div>
    </div>
  `;
}
