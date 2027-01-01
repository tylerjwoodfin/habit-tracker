// Just enough Markdown for a goals note. List numbers are kept as written,
// because "goal 6" should stay goal 6 when an earlier one is removed.

export type Block =
  | { kind: 'heading'; text: string }
  | { kind: 'text'; text: string }
  | { kind: 'numbers'; items: { value: number; text: string }[] }
  | { kind: 'bullets'; items: { text: string }[] }

export function parseNote(markdown: string): { title: string; blocks: Block[] } {
  let title = ''
  const blocks: Block[] = []
  let gap = true
  for (const raw of markdown.split(/\r?\n/)) {
    const line = raw.trim()
    const last = blocks.at(-1)
    const heading = /^#{1,6}\s+(.*)$/.exec(line)
    const number = /^(\d+)[.)]\s+(.*)$/.exec(line)
    const bullet = /^[-*+]\s+(.*)$/.exec(line)
    if (heading) {
      if (!title && !blocks.length) title = heading[1]
      else blocks.push({ kind: 'heading', text: heading[1] })
    } else if (number) {
      const item = { value: Number(number[1]), text: number[2] }
      if (last?.kind === 'numbers') last.items.push(item)
      else blocks.push({ kind: 'numbers', items: [item] })
    } else if (bullet) {
      if (last?.kind === 'bullets') last.items.push({ text: bullet[1] })
      else blocks.push({ kind: 'bullets', items: [{ text: bullet[1] }] })
    } else if (line) {
      if (!gap && last && 'items' in last) last.items.at(-1)!.text += ` ${line}`
      else if (!gap && last?.kind === 'text') last.text += ` ${line}`
      else blocks.push({ kind: 'text', text: line })
    }
    gap = !line
  }
  return { title, blocks }
}

/** Splits **bold** and ~~struck~~ from plain text. */
export function parseInline(text: string): { tag?: 'strong' | 'del'; text: string }[] {
  return text
    .split(/(\*\*.+?\*\*|~~.+?~~)/)
    .filter(Boolean)
    .map((part) => {
      const marked = /^(\*\*|~~)(.+)\1$/.exec(part)
      if (!marked) return { text: part }
      return { tag: marked[1] === '**' ? 'strong' : 'del', text: marked[2] }
    })
}
