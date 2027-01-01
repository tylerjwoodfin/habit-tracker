import confetti from 'canvas-confetti'
import { useCallback, useEffect, useRef, useState } from 'react'
import { longDate, monthGrid, monthName, monthOf, shiftMonth, shortDate } from './calendar'
import { DaySheet } from './DaySheet'
import { Arrow, Flame, Trophy } from './Icons'
import { Goals, Steps } from './Extras'
import type { History } from './types'

const WEEKDAYS = ['S', 'M', 'T', 'W', 'T', 'F', 'S']
const SWIPE = 50

/** Once per good day on this device, so reopening the page stays calm. */
function celebrate(today: string) {
  try {
    if (localStorage.getItem('celebrated') === today) return
    localStorage.setItem('celebrated', today)
  } catch {
    return
  }
  void confetti({
    particleCount: 130,
    spread: 80,
    startVelocity: 42,
    origin: { y: 0.65 },
    colors: ['#35c463', '#ffc531', '#ff7a2f', '#ff6fa3', '#7b6cf6'],
    disableForReducedMotion: true,
  })
}

function cheer({ today, streak, days }: History): string {
  if (days[today].good) {
    return streak.current === streak.max ? 'Best streak ever. Look at you!' : "Today's square is yours."
  }
  const left = [days[today].sleep, days[today].exercise, days[today].food].filter((c) => !c.ok).length
  return `${left} to go for today's square.`
}

export function App() {
  const [history, setHistory] = useState<History>()
  const [error, setError] = useState('')
  const [month, setMonth] = useState('')
  const [direction, setDirection] = useState<'older' | 'newer' | ''>('')
  const [open, setOpen] = useState<string>()
  const touch = useRef<{ x: number; y: number }>(undefined)

  const load = useCallback(async () => {
    try {
      const response = await fetch('/api/history')
      const body = await response.json()
      if (!response.ok) throw new Error(body.error)
      const next = body as History
      setHistory(next)
      setError('')
      setMonth((shown) => shown || monthOf(next.today))
      if (next.days[next.today].good) celebrate(next.today)
    } catch (cause) {
      const known = cause instanceof Error && cause.message.startsWith("Couldn't read")
      setError(known ? cause.message : "Couldn't load your days.")
    }
  }, [])

  useEffect(() => {
    void load()
    const refresh = () => document.visibilityState === 'visible' && void load()
    document.addEventListener('visibilitychange', refresh)
    return () => document.removeEventListener('visibilitychange', refresh)
  }, [load])

  const first = history && monthOf(history.since)
  const last = history && monthOf(history.today)
  const go = useCallback(
    (by: number) => {
      const next = shiftMonth(month, by)
      if (!first || !last || next < first || next > last) return
      setDirection(by < 0 ? 'older' : 'newer')
      setMonth(next)
    },
    [month, first, last],
  )

  useEffect(() => {
    const onKey = (event: KeyboardEvent) => {
      if (open) return
      if (event.key === 'ArrowLeft') go(-1)
      if (event.key === 'ArrowRight') go(1)
    }
    window.addEventListener('keydown', onKey)
    return () => window.removeEventListener('keydown', onKey)
  }, [go, open])

  // Reloading also gets back to sign-in when the session has run out.
  const problem = error && (
    <div className="problem" role="alert">
      <p>{error}</p>
      <button onClick={() => location.reload()}>Try again</button>
    </div>
  )
  if (!history || !month) {
    return <main>{problem || <p className="loading" role="status">Counting squares…</p>}</main>
  }

  const { today, streak, days } = history
  const grid = monthGrid(month)
  const greens = grid.filter((iso) => iso && days[iso]?.good).length

  return (
    <main>
      {problem}
      <header>
        <button className="nav" aria-label="Previous month" disabled={month === first} onClick={() => go(-1)}>
          <Arrow />
        </button>
        <h1 aria-live="polite">
          {monthName(month)} <span>{month.slice(0, 4)}</span>
        </h1>
        <button className="nav" aria-label="Next month" disabled={month === last} onClick={() => go(1)}>
          <Arrow flip />
        </button>
      </header>

      <section
        className="board"
        aria-label={`${greens} good days in ${monthName(month)}`}
        onTouchStart={(event) => {
          touch.current = { x: event.touches[0].clientX, y: event.touches[0].clientY }
        }}
        onTouchEnd={(event) => {
          if (!touch.current) return
          const x = event.changedTouches[0].clientX - touch.current.x
          const y = event.changedTouches[0].clientY - touch.current.y
          if (Math.abs(x) > SWIPE && Math.abs(x) > Math.abs(y) * 1.5) go(x > 0 ? -1 : 1)
        }}
      >
        <div className="grid weekdays" aria-hidden>
          {WEEKDAYS.map((name, i) => (
            <span key={i}>{name}</span>
          ))}
        </div>
        <div className={`grid days ${direction}`} key={month}>
          {grid.map((iso, i) => {
            if (!iso) return <span key={`blank-${i}`} className="blank" />
            const number = Number(iso.slice(8))
            const day = days[iso]
            if (!day) return <span key={iso} className="tile out">{number}</span>
            const names = ['tile', day.good && 'green', iso === today && 'today']
            const state = day.good ? 'good standing' : iso === today ? 'in progress' : 'not in good standing'
            return (
              <button
                key={iso}
                className={names.filter(Boolean).join(' ')}
                style={{ animationDelay: `${number * 12}ms` }}
                aria-label={`${longDate(iso)}, ${state}`}
                onClick={() => setOpen(iso)}
              >
                {number}
              </button>
            )
          })}
        </div>
      </section>

      <section className="streaks" aria-label="Streaks">
        <div className="streak">
          <Flame lit={streak.current > 0} />
          <p><strong>{streak.current}</strong> current streak</p>
        </div>
        <div className="streak">
          <Trophy />
          <p>
            <strong>{streak.max}</strong> max streak
            {streak.maxEnd && streak.max > streak.current && <small>ended {shortDate(streak.maxEnd)}</small>}
          </p>
        </div>
      </section>

      {month === last ? (
        <p className="cheer">{cheer(history)}</p>
      ) : (
        <button className="back" onClick={() => { setDirection('newer'); setMonth(last!) }}>
          Back to today
        </button>
      )}

      <Steps steps={history.steps} />
      <Goals goals={history.goals} />

      {open && days[open] && (
        <DaySheet iso={open} day={days[open]} today={today} history={history} onSaved={load} onClose={() => setOpen(undefined)} />
      )}
    </main>
  )
}
