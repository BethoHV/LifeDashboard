import { MAX_QUANTITY, UNIT_BY_KEY } from '../constants/units'

const numberFormat = new Intl.NumberFormat('pt-BR', { maximumFractionDigits: 3 })

/** 1.5 -> "1,5" */
export function formatNumber(value) {
  return numberFormat.format(value)
}

/** (1.5, 'kg') -> "1,5 kg"; (2, 'un') -> "2" */
export function formatQuantity(quantity, unit) {
  const number = formatNumber(quantity)
  if (!unit || unit === 'un') return number
  return `${number} ${UNIT_BY_KEY[unit]?.label ?? unit}`
}

/** Arredonda para 3 casas, como o backend. */
export function roundQuantity(value) {
  return Math.round(value * 1000) / 1000
}

/** Converte o que veio do campo (número ou texto com vírgula) numa quantidade válida, ou null. */
export function toQuantity(value) {
  const number = roundQuantity(Number(String(value).trim().replace(',', '.')))
  if (!Number.isFinite(number) || number <= 0 || number > MAX_QUANTITY) return null
  return number
}
