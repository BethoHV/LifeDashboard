// Mantenha em sincronia com backend/app/schemas/shopping.py (Category).
// A ordem é a dos corredores do mercado: é a ordem dos grupos na lista.
export const CATEGORIES = [
  { key: 'hortifruti', emoji: '🥬', label: 'Hortifrúti' },
  { key: 'padaria', emoji: '🥖', label: 'Padaria' },
  { key: 'carnes', emoji: '🥩', label: 'Carnes' },
  { key: 'laticinios', emoji: '🧀', label: 'Frios e laticínios' },
  { key: 'mercearia', emoji: '🍝', label: 'Mercearia' },
  { key: 'congelados', emoji: '🧊', label: 'Congelados' },
  { key: 'bebidas', emoji: '🥤', label: 'Bebidas' },
  { key: 'limpeza', emoji: '🧼', label: 'Limpeza' },
  { key: 'higiene', emoji: '🧴', label: 'Higiene' },
  { key: 'pet', emoji: '🐾', label: 'Pet' },
  { key: 'outros', emoji: '📦', label: 'Outros' },
]

export const NO_CATEGORY = { key: null, emoji: '🏷️', label: 'Sem categoria' }

export const CATEGORY_BY_KEY = Object.fromEntries(CATEGORIES.map((c) => [c.key, c]))
