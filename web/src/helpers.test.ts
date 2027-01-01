import { expect, test } from 'vitest'
import { eveningBefore, monthGrid, shiftMonth } from './calendar'
import { duration, exerciseReason, foodReason, sleepReason } from './reasons'

test('months shift across years', () => {
  expect(shiftMonth('2030-01', -1)).toBe('2029-12')
  expect(shiftMonth('2030-12', 1)).toBe('2031-01')
})

test('the grid starts on Sunday and has every day', () => {
  const grid = monthGrid('2028-02') // a leap year, starting on a Tuesday
  expect(grid.slice(0, 3)).toEqual([null, null, '2028-02-01'])
  expect(grid.at(-1)).toBe('2028-02-29')
  expect(monthGrid('2030-03')).toHaveLength(31 + 5) // the clocks change this month
})

test('a night just under 7 hours never reads as 7h', () => {
  expect(duration(6.999)).toBe('6h 59m')
  expect(duration(7.5)).toBe('7h 30m')
})

test('a night is named by the evening it began', () => {
  expect(eveningBefore('2030-03-01')).toBe('2030-02-28')
})

test('reasons', () => {
  const night = { date: '2030-05-20', hours: null }
  expect(sleepReason({ ok: false, nights: [night] })).toBe('No sleep recorded in these 3 nights')
  expect(sleepReason({ ok: true, nights: [night, { ...night, hours: 8 }] })).toContain('8h 0m')
  expect(exerciseReason({ ok: true, last: '2030-05-20' }, '2030-05-20')).toBe('Worked out this day')
  expect(exerciseReason({ ok: false, last: '2030-05-14' }, '2030-05-20')).toContain('6 days')
  expect(foodReason({ ok: true, entries: 1 })).toBe('1 thing logged')
})
