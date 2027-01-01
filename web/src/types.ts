export interface Day {
  good: boolean
  sleep: { ok: boolean; nights: { date: string; hours: number | null }[] }
  exercise: { ok: boolean; last: string | null }
  food: { ok: boolean; entries: number }
}

export interface DayDetails {
  sleep: number | null
  steps: number | null
  food: { food: string; calories: number }[]
}

export interface Failed {
  error: string
}

export interface History {
  today: string
  since: string
  streak: { current: number; max: number; maxEnd: string | null }
  days: Record<string, Day>
  steps: { average: number | null; days: number } | Failed
  exerciseUrl: string | null
  goals: { markdown: string | null; year: number | null } | Failed
}
