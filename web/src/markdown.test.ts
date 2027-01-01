import { expect, test } from 'vitest'
import { parseInline, parseNote } from './markdown'

test('the first heading is the title and numbers stay as written', () => {
  const note = parseNote('# My goals\n\n## Theme\nOne line\nand more.\n\n1. First\n3. Third\n   wrapped\n\n- A bullet\n')
  expect(note).toEqual({
    title: 'My goals',
    blocks: [
      { kind: 'heading', text: 'Theme' },
      { kind: 'text', text: 'One line and more.' },
      { kind: 'numbers', items: [{ value: 1, text: 'First' }, { value: 3, text: 'Third wrapped' }] },
      { kind: 'bullets', items: [{ text: 'A bullet' }] },
    ],
  })
})

test('bold and strikethrough are split out, and the rest stays plain text', () => {
  expect(parseInline('a **b** ~~c~~ <i>d</i>')).toEqual([
    { text: 'a ' },
    { tag: 'strong', text: 'b' },
    { text: ' ' },
    { tag: 'del', text: 'c' },
    { text: ' <i>d</i>' },
  ])
})
