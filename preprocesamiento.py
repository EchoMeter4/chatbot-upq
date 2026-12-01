import re
import unicodedata


def limpiar_texto(texto):
    """Pasa a minúsculas, quita acentos y signos de puntuación y deja un solo espacio entre palabras."""
    texto = str(texto).lower()
    texto = unicodedata.normalize("NFD", texto)
    texto = "".join(c for c in texto if unicodedata.category(c) != "Mn")
    texto = re.sub(r"[^a-z0-9\s]", " ", texto)
    texto = re.sub(r"\s+", " ", texto).strip()
    return texto
