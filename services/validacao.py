"""Regras de validação em Python puro (sem banco e sem JavaScript)."""
import re
import unicodedata
from datetime import date
from urllib.parse import urlparse

# DDDs em uso no Brasil
DDDS = {
    11, 12, 13, 14, 15, 16, 17, 18, 19, 21, 22, 24, 27, 28,
    31, 32, 33, 34, 35, 37, 38, 41, 42, 43, 44, 45, 46, 47, 48, 49,
    51, 53, 54, 55, 61, 62, 63, 64, 65, 66, 67, 68, 69,
    71, 73, 74, 75, 77, 79, 81, 82, 83, 84, 85, 86, 87, 88, 89,
    91, 92, 93, 94, 95, 96, 97, 98, 99,
}

FORMATO_EMAIL = re.compile(r"[^@\s]+@[^@\s]+\.[^@\s]{2,}")


def email_valido(texto):
    """Confere o formato (algo@dominio.xx) no servidor, sem depender do navegador."""
    return FORMATO_EMAIL.fullmatch(texto.strip()) is not None


# DDD + celular (9 e mais 8 dígitos) ou fixo (começa em 2 a 5, 8 dígitos)
FORMATO_TELEFONE = re.compile(r"\(?([1-9][0-9])\)? ?(9[0-9]{4}|[2-5][0-9]{3})-?([0-9]{4})")


def formatar_telefone(texto):
    """Devolve o número no padrão (84) 99999-9999, ou None se for inválido."""
    partes = FORMATO_TELEFONE.fullmatch(texto.strip())
    if not partes or int(partes.group(1)) not in DDDS:
        return None
    ddd, inicio, fim = partes.groups()
    return f"({ddd}) {inicio}-{fim}"


def ler_nascimento(texto):
    """Devolve (data, erro)."""
    try:
        nascimento = date.fromisoformat(texto)
    except ValueError:
        return None, "Informe a data de nascimento."
    hoje = date.today()
    idade = hoje.year - nascimento.year - ((hoje.month, hoje.day) < (nascimento.month, nascimento.day))
    if not 10 <= idade <= 120:
        return None, "Confira a data de nascimento."
    return nascimento, None


def link_valido(texto):
    """Aceita só endereços http ou https."""
    try:
        partes = urlparse(texto)
    except ValueError:
        return False
    return partes.scheme in ("http", "https") and bool(partes.netloc) and " " not in texto


def _simplificar(texto):
    sem_acento = unicodedata.normalize("NFKD", texto)
    return "".join(c for c in sem_acento if not unicodedata.combining(c)).casefold()


def combina(busca, *textos):
    """Pesquisa que ignora maiúsculas e acentos."""
    return _simplificar(busca) in _simplificar(" ".join(textos))
