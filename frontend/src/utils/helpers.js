export function formatScore(score, max) {
  if (max <= 0) return '0.0';
  return `${Number(score).toFixed(1)} / ${Number(max).toFixed(1)}`;
}

export function formatPercentage(score, max) {
  if (max <= 0) return '0%';
  const pct = (score / max) * 100;
  return `${pct.toFixed(1)}%`;
}

export function formatDate(isoStr) {
  if (!isoStr) return '';
  const d = new Date(isoStr);
  return d.toLocaleDateString('en-US', {
    month: 'short',
    day: 'numeric',
    year: 'numeric',
    hour: '2-digit',
    minute: '2-digit'
  });
}

export function truncate(text, length = 80) {
  if (!text) return '';
  return text.length > length ? text.substring(0, length) + '...' : text;
}
