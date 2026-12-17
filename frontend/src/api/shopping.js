import { request } from './client'

const BASE = '/shopping'

export const shoppingApi = {
  // Itens da lista
  list: () => request(`${BASE}/items`),
  create: (data) => request(`${BASE}/items`, { method: 'POST', body: data }),
  update: (id, changes) => request(`${BASE}/items/${id}`, { method: 'PATCH', body: changes }),
  remove: (id) => request(`${BASE}/items/${id}`, { method: 'DELETE' }),
  restore: (id) => request(`${BASE}/items/${id}/restore`, { method: 'POST' }),

  // Produtos (sugestões)
  searchProducts: (q, limit = 6) => request(`${BASE}/products`, { params: { q, limit } }),
}
