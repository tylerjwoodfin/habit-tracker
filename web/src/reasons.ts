import { daysBetween, shortDate } from './calendar'
import type { Day } from './types'

/** 7h 46m. Rounds down, so 6.999 hours never reads as 7h. */
export function duration(hours: number): string {
  const minutes = Math.floor(hours * 60 + 1e-6)
  return `${Math.floor(minutes / 60)}h ${minutes % 60}m`
}

export function sleepReason({ nights }: Day['sleep']): string {
  const known = nights.flatMap((night) => night.hours ?? [])
  if (!known.length) return 'No sleep recorded in these 3 nights'
  return `Best of the last 3 nights: ${duration(Math.max(...known))}`
}

export function exerciseReason({ last }: Day['exercise'], day: string): string {
  if (!last) return 'No workouts yet'
  const ago = daysBetween(last, day)
  if (ago === 0) return 'Worked out this day'
  if (ago === 1) return 'Last workout was the day before'
  if (ago < 15) return `Last workout was ${ago} days before`
  return `Last workout was ${shortDate(last)}`
}

export function foodReason({ entries }: Day['food']): string {
  if (!entries) return 'Nothing logged'
  return entries === 1 ? '1 thing logged' : `${entries} things logged`
}
