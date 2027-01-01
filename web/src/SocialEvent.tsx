import { useRef, useState, type FormEvent } from 'react'
import { longDate } from './calendar'

export function SocialEvent({ iso, onSaved }: { iso: string; onSaved: () => void }) {
  const dialog = useRef<HTMLDialogElement>(null)
  const [name, setName] = useState('')
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState('')
  const [saved, setSaved] = useState('')

  async function save(event: FormEvent) {
    event.preventDefault()
    setSaving(true)
    setError('')
    try {
      const response = await fetch('/api/events', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ day: iso, name }),
      })
      if (!response.ok) throw new Error()
      setSaved((await response.json()).saved)
      setName('')
      dialog.current?.close()
      onSaved()
    } catch {
      setError("That didn't save. Your text is still here, so try again.")
    } finally {
      setSaving(false)
    }
  }

  return (
    <>
      <button
        className="add-event"
        onClick={() => {
          setSaved('')
          setError('')
          dialog.current?.showModal()
        }}
      >
        + Social Event
      </button>
      {saved && <p className="saved" role="status">Added “{saved}” to your goals</p>}
      <dialog ref={dialog} className="event" aria-labelledby="event-title">
        <form onSubmit={save}>
          <h3 id="event-title">Social event</h3>
          <label>
            {longDate(iso)}
            <input
              autoFocus
              required
              maxLength={120}
              placeholder="What was it?"
              aria-label="Event name"
              value={name}
              onChange={(event) => setName(event.target.value)}
            />
          </label>
          {error && <p role="alert">{error}</p>}
          <div className="buttons">
            <button type="button" onClick={() => dialog.current?.close()}>Cancel</button>
            <button type="submit" disabled={saving || !name.trim()}>{saving ? 'Saving…' : 'Save'}</button>
          </div>
        </form>
      </dialog>
    </>
  )
}
