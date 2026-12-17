import { onBeforeUnmount, ref } from 'vue'

/** Devolve um ref que acompanha uma media query, ex.: '(min-width: 1024px)'. */
export function useMediaQuery(query) {
  const mql = window.matchMedia(query)
  const matches = ref(mql.matches)
  const onChange = (event) => {
    matches.value = event.matches
  }
  mql.addEventListener('change', onChange)
  onBeforeUnmount(() => mql.removeEventListener('change', onChange))
  return matches
}
