// Dates are ISO strings (YYYY-MM-DD) and months are YYYY-MM, so they sort and
// compare as text. UTC keeps the browser's own timezone out of it.

const utc = (iso: string) => new Date(`${iso}T00:00:00Z`)

const format = (iso: string, options: Intl.DateTimeFormatOptions) =>
  new Intl.DateTimeFormat('en-US', { ...options, timeZone: 'UTC' }).format(utc(iso))

export const monthOf = (iso: string) => iso.slice(0, 7)

export function shiftMonth(month: string, by: number): string {
  const [year, number] = month.split('-').map(Number)
  return new Date(Date.UTC(year, number - 1 + by, 1)).toISOString().slice(0, 7)
}

/** The month as six Sunday-first weeks, so every month is the same height. */
export function monthGrid(month: string): (string | null)[] {
  const blanks = utc(`${month}-01`).getUTCDay()
  const length = utc(`${shiftMonth(month, 1)}-01`).getTime() - utc(`${month}-01`).getTime()
  const days = Array.from(
    { length: length / 86_400_000 },
    (_, i) => `${month}-${String(i + 1).padStart(2, '0')}`,
  )
  const cells = [...Array<null>(blanks).fill(null), ...days]
  return [...cells, ...Array<null>(42 - cells.length).fill(null)]
}

export const daysBetween = (from: string, to: string) =>
  Math.round((utc(to).getTime() - utc(from).getTime()) / 86_400_000)

/** The evening a night began, from the morning it ended. */
export const eveningBefore = (iso: string) =>
  new Date(utc(iso).getTime() - 86_400_000).toISOString().slice(0, 10)

export const monthName = (month: string) => format(`${month}-01`, { month: 'long' })
export const longDate = (iso: string) =>
  format(iso, { weekday: 'long', month: 'long', day: 'numeric' })
export const shortDate = (iso: string) =>
  format(iso, { month: 'short', day: 'numeric', year: 'numeric' })
export const weekday = (iso: string) => format(iso, { weekday: 'short' })
