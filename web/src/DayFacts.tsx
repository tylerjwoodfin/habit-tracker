import { useEffect, useState, type ReactNode } from 'react'
import { daysBetween, weekday } from './calendar'
import { Arrow } from './Icons'
import { duration } from './reasons'
import type { DayDetails } from './types'

const count = (value: number) => value.toLocaleString('en-US')

/** Why a number is missing: the day or night may not be over, or sent yet. */
function missing(iso: string, today: string, what: 'sleep' | 'steps'): string {
  const ago = daysBetween(iso, today)
  if (ago === 0) return what === 'sleep' ? 'Tonight' : 'After today'
  return ago === 1 ? 'Not in yet' : 'Not recorded'
}

export function DayFacts({ iso, today, children }: { iso: string; today: string; children: ReactNode }) {
  const [details, setDetails] = useState<DayDetails>()
  const [failed, setFailed] = useState(false)

  useEffect(() => {
    const request = new AbortController()
    fetch(`/api/days/${iso}`, { signal: request.signal })
      .then((response) => (response.ok ? response.json() : Promise.reject(new Error())))
      .then(setDetails)
      .catch(() => request.signal.aborted || setFailed(true))
    return () => request.abort()
  }, [iso])

  if (failed) {
    return (
      <div className="facts">
        <p role="alert">Couldn't load sleep, steps and food.</p>
        {children}
      </div>
    )
  }

  const fact = (value: string | null | undefined, what: 'sleep' | 'steps') => {
    if (!details) return <dd className="none">…</dd>
    return value ? <dd>{value}</dd> : <dd className="none">{missing(iso, today, what)}</dd>
  }
  const food = details?.food ?? []
  const total = food.reduce((sum, item) => sum + item.calories, 0)

  return (
    <div className="facts" aria-busy={!details}>
      <dl>
        <div>
          <dt>{weekday(iso)} night's sleep</dt>
          {fact(details && details.sleep !== null ? duration(details.sleep) : null, 'sleep')}
        </div>
        <div>
          <dt>Steps</dt>
          {fact(details && details.steps !== null ? count(details.steps) : null, 'steps')}
        </div>
      </dl>
      {food.length ? (
        <details className="food">
          <summary>
            Food <b>{count(total)} calories</b>
            <Arrow flip />
          </summary>
          <ul>
            {food.map((item, i) => (
              <li key={i}>
                <span>{item.food}</span>
                <span>{count(item.calories)}</span>
              </li>
            ))}
          </ul>
        </details>
      ) : (
        <p className="food empty">{details ? 'No food logged' : 'Food …'}</p>
      )}
      {children}
    </div>
  )
}
