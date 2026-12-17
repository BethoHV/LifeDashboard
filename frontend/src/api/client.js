const BASE_URL = (import.meta.env.VITE_API_URL || '/api').replace(/\/$/, '')
const OFFLINE_MESSAGE = 'Não foi possível conectar ao servidor.'
// Respostas do proxy do Vite (ou de um gateway) quando o backend está fora do ar
const GATEWAY_ERRORS = new Set([502, 503, 504])

export class ApiError extends Error {
  constructor(message, status) {
    super(message)
    this.name = 'ApiError'
    this.status = status
  }
}

function messageFrom(data, status) {
  const detail = data?.detail
  if (typeof detail === 'string') return detail
  // Erros de validação do FastAPI chegam como lista: [{ loc, msg }]
  if (Array.isArray(detail) && detail.length) {
    const { loc = [], msg } = detail[0]
    const field = loc.filter((part) => part !== 'body').join('.')
    return field ? `${field}: ${msg}` : msg
  }
  return `Erro inesperado do servidor (${status}).`
}

export async function request(path, { method = 'GET', body, params } = {}) {
  const options = { method }
  if (params) path += `?${new URLSearchParams(params)}`
  if (body !== undefined) {
    options.headers = { 'Content-Type': 'application/json' }
    options.body = JSON.stringify(body)
  }

  let response
  try {
    response = await fetch(`${BASE_URL}${path}`, options)
  } catch {
    throw new ApiError(OFFLINE_MESSAGE, 0)
  }

  if (response.status === 204) return null
  const data = await response.json().catch(() => null)
  if (!response.ok) {
    const message =
      GATEWAY_ERRORS.has(response.status) && !data?.detail
        ? OFFLINE_MESSAGE
        : messageFrom(data, response.status)
    throw new ApiError(message, response.status)
  }
  return data
}
