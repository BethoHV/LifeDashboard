/** Igual a backend/app/text.py: "  Pão " e "pao" viram a mesma chave. */
export function normalizeKey(text) {
  return text
    .normalize('NFKD')
    .replace(/\p{M}/gu, '')
    .toLowerCase()
    .split(/\s+/)
    .filter(Boolean)
    .join(' ')
}
