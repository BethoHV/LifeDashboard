// Mantenha em sincronia com backend/app/schemas/shopping.py (Category)
export const CATEGORIES = [
  { key: 'alimentos', emoji: '🍎', label: 'Alimentos' },
  { key: 'limpeza', emoji: '🧼', label: 'Limpeza' },
  { key: 'higiene', emoji: '🧴', label: 'Higiene' },
  { key: 'bebidas', emoji: '🥤', label: 'Bebidas' },
  { key: 'outros', emoji: '📦', label: 'Outros' },
]

export const CATEGORY_BY_KEY = Object.fromEntries(CATEGORIES.map((c) => [c.key, c]))
