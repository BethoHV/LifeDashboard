import { request } from './client'

const PATH = '/shopping/items'

export const shoppingApi = {
  list: () => request(PATH),
  create: (data) => request(PATH, { method: 'POST', body: data }),
  update: (id, changes) => request(`${PATH}/${id}`, { method: 'PATCH', body: changes }),
  remove: (id) => request(`${PATH}/${id}`, { method: 'DELETE' }),
}
