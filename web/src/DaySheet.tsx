import { useEffect, useRef } from 'react'
import { eveningBefore, longDate, weekday } from './calendar'
import { DayFacts } from './DayFacts'
import { Arrow, Mark } from './Icons'
import { duration, exerciseReason, foodReason, sleepReason } from './reasons'
import { SocialEvent } from './SocialEvent'
import type { Day, History } from './types'

interface Props {
  iso: string
  day: Day
  today: string
  history: History
  onSaved: () => void
  onClose: () => void
}

export function DaySheet({ iso, day, today, history, onSaved, onClose }: Props) {
  const dialog = useRef<HTMLDialogElement>(null)
  useEffect(() => {
    const element = dialog.current
    element?.showModal()
    return () => element?.close()
  }, [])

  const checks = [
    { name: 'Sleep', ok: day.sleep.ok, why: sleepReason(day.sleep) },
    { name: 'Exercise', ok: day.exercise.ok, why: exerciseReason(day.exercise, iso) },
    { name: 'Food log', ok: day.food.ok, why: foodReason(day.food) },
  ]
  const met = checks.filter((check) => check.ok).length
  const verdict = day.good ? 'Good standing!' : `${met} of 3${iso === today ? ' so far' : ''}`

  const { goals, exerciseUrl } = history
  const canLog =
    !('error' in goals) && goals.markdown !== null && (!goals.year || goals.year === Number(iso.slice(0, 4)))

  return (
    <dialog
      ref={dialog}
      className="sheet"
      aria-labelledby="sheet-title"
      onClose={(event) => event.target === dialog.current && onClose()}
      onClick={(event) => event.target === dialog.current && dialog.current.close()}
    >
      <div className="sheet-body">
        <p className="sheet-date">{longDate(iso)}</p>
        <h2 id="sheet-title" className={day.good ? 'good' : ''}>
          {verdict}
        </h2>
        <ul className="checks">
          {checks.map((check) => {
            const row = (
              <>
                <span className="badge">
                  <Mark ok={check.ok} />
                </span>
                <div>
                  <strong>
                    {check.name}
                    <span className="sr-only">{check.ok ? ': met' : ': not met'}</span>
                  </strong>
                  <p>{check.why}</p>
                  {check.name === 'Sleep' && (
                    <ol className="nights">
                      {[...day.sleep.nights].reverse().map((night) => (
                        <li key={night.date} className={(night.hours ?? 0) > 7 ? 'ok' : ''}>
                          {weekday(eveningBefore(night.date))} {night.hours === null ? '–' : duration(night.hours)}
                        </li>
                      ))}
                    </ol>
                  )}
                </div>
              </>
            )
            return (
              <li key={check.name} className={check.ok ? 'ok' : ''}>
                {check.name === 'Exercise' && exerciseUrl ? (
                  <a href={exerciseUrl} target="_blank" rel="noreferrer">
                    {row}
                    <Arrow flip />
                  </a>
                ) : (
                  row
                )}
              </li>
            )
          })}
        </ul>
        <DayFacts iso={iso} today={today}>
          {canLog && <SocialEvent iso={iso} onSaved={onSaved} />}
        </DayFacts>
        <button className="close" onClick={() => dialog.current?.close()}>
          Close
        </button>
      </div>
    </dialog>
  )
}
