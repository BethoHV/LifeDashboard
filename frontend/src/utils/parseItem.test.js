import { describe, expect, it } from 'vitest'
import { parseItemText } from './parseItem'

const parsed = (name, quantity = null, unit = null) => ({ name, quantity, unit })

describe('parseItemText', () => {
  it.each([
    ['2kg arroz', parsed('arroz', 2, 'kg')],
    ['2 kg arroz', parsed('arroz', 2, 'kg')],
    ['2 kg de arroz', parsed('arroz', 2, 'kg')],
    ['1,5 L leite', parsed('leite', 1.5, 'l')],
    ['1.5 litros de leite', parsed('leite', 1.5, 'l')],
    ['200g presunto', parsed('presunto', 200, 'g')],
    ['1 dúzia de ovos', parsed('ovos', 1, 'dz')],
    ['2 pacotes de café', parsed('café', 2, 'pct')],
    ['3 ovos', parsed('ovos', 3)],
    ['2x leite', parsed('leite', 2)],
    ['2 x leite', parsed('leite', 2)],
  ])('quantidade no começo: %s', (text, expected) => {
    expect(parseItemText(text)).toEqual(expected)
  })

  it.each([
    ['arroz 2kg', parsed('arroz', 2, 'kg')],
    ['arroz 2 kg', parsed('arroz', 2, 'kg')],
    ['ovos 1 dz', parsed('ovos', 1, 'dz')],
    ['leite x2', parsed('leite', 2)],
    ['leite x 2', parsed('leite', 2)],
    ['pão francês 6', parsed('pão francês', 6)],
    ['Queijo 0,3 KG', parsed('Queijo', 0.3, 'kg')],
  ])('quantidade no fim: %s', (text, expected) => {
    expect(parseItemText(text)).toEqual(expected)
  })

  it.each([
    ['Arroz', 'Arroz'],
    ['  Pão   de  forma ', 'Pão de forma'],
    ['Pão 7 grãos', 'Pão 7 grãos'], // "7 grãos" não é quantidade
    ['Leite 2%', 'Leite 2%'],
    ['7up', '7up'],
    ['2kg', '2kg'], // sem nome, mantém o texto
    ['0 arroz', '0 arroz'], // quantidade inválida
  ])('sem quantidade: %s', (text, name) => {
    expect(parseItemText(text)).toEqual(parsed(name))
  })

  it('não confunde a primeira letra do nome com unidade', () => {
    expect(parseItemText('2 laranjas')).toEqual(parsed('laranjas', 2))
    expect(parseItemText('3 garrafas de água')).toEqual(parsed('garrafas de água', 3))
  })
})
