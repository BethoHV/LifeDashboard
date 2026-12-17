import unicodedata


def normalize_key(text: str) -> str:
    """Chave para comparar nomes: sem acentos, sem maiúsculas e com espaços simples.

    "  Pão  de   Forma" -> "pao de forma"
    """
    decomposed = unicodedata.normalize("NFKD", text)
    without_accents = "".join(ch for ch in decomposed if not unicodedata.combining(ch))
    return " ".join(without_accents.casefold().split())
