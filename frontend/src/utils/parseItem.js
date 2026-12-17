import { toQuantity } from './format'

// Formas aceitas para cada unidade (minúsculas)
const UNIT_ALIASES = {
  un: ['un', 'und', 'unid', 'unidade', 'unidades'],
  kg: ['kg', 'kgs', 'kilo', 'kilos', 'quilo', 'quilos'],
  g: ['g', 'gr', 'grs', 'grama', 'gramas'],
  l: ['l', 'lt', 'lts', 'litro', 'litros'],
  ml: ['ml'],
  pct: ['pct', 'pcts', 'pacote', 'pacotes'],
  cx: ['cx', 'cxs', 'caixa', 'caixas'],
  dz: ['dz', 'duzia', 'duzias', 'dúzia', 'dúzias'],
}

const ALIAS_TO_UNIT = new Map(
  Object.entries(UNIT_ALIASES).flatMap(([unit, aliases]) => aliases.map((a) => [a, unit])),
)

// Aliases mais longos primeiro, para "kg" não ser lido como "k" + "g"
const UNIT = [...ALIAS_TO_UNIT.keys()].sort((a, b) => b.length - a.length).join('|')
const NUMBER = String.raw`(\d+(?:[.,]\d+)?)`

// "2kg arroz", "2 kg de arroz", "2x leite", "3 ovos"
const LEADING = new RegExp(String.raw`^${NUMBER}\s*(?:(${UNIT})|x)?(?=\s)\s+(?:de\s+)?(.+)$`, 'i')
// "arroz 2kg", "leite x2", "ovos 1 dz", "pão 6"
const TRAILING = new RegExp(String.raw`^(.+?)\s+(?:x\s*)?${NUMBER}\s*(${UNIT})?$`, 'i')

/**
 * Lê quantidade e unidade escritas junto com o nome.
 * Devolve { name, quantity, unit }; quantity/unit ficam null quando não foram escritos.
 */
export function parseItemText(text) {
  const clean = text.trim().replace(/\s+/g, ' ')

  let match = clean.match(LEADING)
  if (match) {
    const [, number, unit, name] = match
    const result = build(name, number, unit)
    if (result) return result
  }

  match = clean.match(TRAILING)
  if (match) {
    const [, name, number, unit] = match
    const result = build(name, number, unit)
    if (result) return result
  }

  return { name: clean, quantity: null, unit: null }
}

function build(name, number, unit) {
  const quantity = toQuantity(number)
  const trimmed = name.trim()
  if (quantity === null || !trimmed) return null
  return {
    name: trimmed,
    quantity,
    unit: unit ? ALIAS_TO_UNIT.get(unit.toLowerCase()) : null,
  }
}
