"""Découpage d'un avis en mots, en gardant la négation."""
import re
import unicodedata

NEGATIONS = {"pas", "jamais", "aucun", "aucune", "sans", "rien", "ni", "guere"}
PORTEE = 3  # nombre de mots marqués après une négation


def decouper(texte: str) -> list[str]:
    """« pas satisfait » donne ["pas", "non_satisfait"]. La ponctuation arrête la négation."""
    texte = unicodedata.normalize("NFD", texte.lower())
    texte = "".join(c for c in texte if not unicodedata.combining(c))
    mots, reste = [], 0
    for mot in re.findall(r"[a-z0-9]+|[.!?,;:]", texte):
        if not mot[0].isalnum():
            reste = 0
            continue
        if reste and mot not in NEGATIONS:
            mots.append("non_" + mot)
            reste -= 1
        else:
            mots.append(mot)
        if mot in NEGATIONS:
            reste = PORTEE
    return [m for m in mots if len(m) > 1]
