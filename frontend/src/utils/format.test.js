import { describe, expect, it } from 'vitest'
import { formatQuantity, toQuantity } from './format'

describe('formatQuantity', () => {
  it('omite a unidade "un"', () => {
    expect(formatQuantity(2, 'un')).toBe('2')
  })

  it('usa vírgula e mostra a unidade', () => {
    expect(formatQuantity(1.5, 'kg')).toBe('1,5 kg')
    expect(formatQuantity(0.5, 'l')).toBe('0,5 L')
  })
})

describe('toQuantity', () => {
  it.each([
    ['2', 2],
    ['1,5', 1.5],
    [' 0.25 ', 0.25],
    [3, 3],
    ['1.23456', 1.235],
  ])('%s -> %s', (input, expected) => {
    expect(toQuantity(input)).toBe(expected)
  })

  it.each(['', 'abc', '0', '-1', '10000', '0.0001'])('rejeita %j', (input) => {
    expect(toQuantity(input)).toBeNull()
  })
})
