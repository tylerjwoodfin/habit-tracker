import { Arrow, Shoe } from './Icons'
import { parseInline, parseNote } from './markdown'
import type { History } from './types'

export function Steps({ steps }: { steps: History['steps'] }) {
  const failed = 'error' in steps
  const average = failed ? null : steps.average
  let note = 'steps a day, 7-day average'
  if (failed) note = steps.error
  else if (average === null) note = 'No steps from the last 7 days yet'
  else if (steps.days < 7) note = `steps a day, from ${steps.days} of the last 7 days`
  return (
    <section className="steps" aria-label="Steps">
      <Shoe />
      <p>
        {average !== null && <strong>{average.toLocaleString('en-US')}</strong>}
        {note}
      </p>
    </section>
  )
}

const Inline = ({ text }: { text: string }) =>
  parseInline(text).map(({ tag: Tag, text: part }, i) => (Tag ? <Tag key={i}>{part}</Tag> : part))

const titleCase = (text: string) => text.replace(/(^|\s)\p{Ll}/gu, (letter) => letter.toUpperCase())

export function Goals({ goals }: { goals: History['goals'] }) {
  if ('error' in goals) return <p className="cheer">{goals.error}</p>
  if (!goals.markdown) return null
  const { title, blocks } = parseNote(goals.markdown)
  return (
    <details className="goals">
      <summary>
        {titleCase(title || 'Goals')}
        <Arrow flip />
      </summary>
      <div>
        {blocks.map((block, i) => {
          if (block.kind === 'heading') return <h3 key={i}><Inline text={block.text} /></h3>
          if (block.kind === 'text') return <p key={i}><Inline text={block.text} /></p>
          if (block.kind === 'bullets')
            return <ul key={i}>{block.items.map((item, n) => <li key={n}><Inline text={item.text} /></li>)}</ul>
          return (
            <ol key={i}>
              {block.items.map((item, n) => <li key={n} value={item.value}><Inline text={item.text} /></li>)}
            </ol>
          )
        })}
      </div>
    </details>
  )
}
