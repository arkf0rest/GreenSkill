from functools import lru_cache


@lru_cache(maxsize=None)
def indice(code_postal):
    return len(code_postal) * 7


@lru_cache(maxsize=512)
def indice_borne(code_postal):
    return len(code_postal) * 7
