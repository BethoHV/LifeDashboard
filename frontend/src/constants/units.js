// Mantenha em sincronia com backend/app/schemas/shopping.py (Unit).
// `step` é quanto os botões + e − somam ou tiram.
export const UNITS = [
  { key: 'un', label: 'un', step: 1 },
  { key: 'kg', label: 'kg', step: 0.5 },
  { key: 'g', label: 'g', step: 100 },
  { key: 'l', label: 'L', step: 0.5 },
  { key: 'ml', label: 'ml', step: 100 },
  { key: 'pct', label: 'pct', step: 1 },
  { key: 'cx', label: 'cx', step: 1 },
  { key: 'dz', label: 'dz', step: 1 },
]

export const UNIT_BY_KEY = Object.fromEntries(UNITS.map((u) => [u.key, u]))

export const MAX_QUANTITY = 9999
