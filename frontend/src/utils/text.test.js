import { describe, expect, it } from 'vitest'
import { normalizeKey } from './text'

describe('normalizeKey', () => {
  it.each([
    ['Pão', 'pao'],
    ['  PÃO   de  Forma ', 'pao de forma'],
    ['Café', 'cafe'],
    ['Maçã', 'maca'],
  ])('%j -> %j', (input, expected) => {
    expect(normalizeKey(input)).toBe(expected)
  })
})
