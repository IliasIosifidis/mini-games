// Small display helpers.

/** 0.8045 -> "80.5%" */
export function percent(fraction) {
  return `${(fraction * 100).toFixed(1)}%`
}

/** ISO timestamp -> date and time in the browser's locale, e.g. "6 Dec 2026, 09:59" */
export function dateTime(isoTimestamp) {
  return new Date(isoTimestamp).toLocaleString(undefined, { dateStyle: 'medium', timeStyle: 'short' })
}
