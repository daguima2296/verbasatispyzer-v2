"""Repérer l'ironie : on cache le compliment et on relit le reste.

« Bravo, colis perdu » : sans « Bravo », il ne reste qu'une plainte. Le compliment se moquait.
« Super, mais livré en retard » : le « mais » annonce une nuance, pas une moquerie.
Les expressions sont dans indices.json, partagées avec la version JavaScript.
"""
import json
import re
import unicodedata
from pathlib import Path

INDICES = {k: re.compile(v) for k, v in json.loads(Path(__file__).with_name("indices.json").read_text("utf-8")).items()}
SEUIL = .2    # le reste de l'avis doit être nettement négatif
VOISINAGE = 45  # un « mais » compte s'il est à moins de 45 caractères du compliment


def nu(texte: str) -> str:
    """Minuscules sans accents, chaque lettre gardant sa position."""
    t = unicodedata.normalize("NFC", texte)
    return "".join(unicodedata.normalize("NFD", c.lower())[0] for c in t).replace("’", "'").replace("`", "'")


def compliments(texte: str) -> list[tuple[int, int]]:
    """Les compliments qui pourraient être moqueurs, avec leur position."""
    t = nu(texte)
    if INDICES["heureusement"].search(t):
        return []
    polis = [m.span() for m in INDICES["politesse"].finditer(t)]
    # « Super » seul en début de phrase, ou « merci » en tête : pas au milieu, où il est souvent sincère.
    seuls = [m.span() for m in INDICES["interjection"].finditer(t) if re.search(r"(?:^|[.!?,;:)…])\s*$", t[:m.start()])
             and not ("merci" in m[0] and m.start() > 0 and not re.search(r"amazon|cdiscount|c discount|wish|rakuten|ebay", m[0]))]
    trouves = []
    for a, b in sorted(seuls + [m.span() for m in INDICES["eloge"].finditer(t)]):
        if trouves and a < trouves[-1][1]:
            continue
        if any(x < b and a < y for x, y in polis) or re.search(r"\b(?:pas|plus|jamais|ni|peu)\s+(?:\w+\s+)?$", t[:a]):
            continue
        if INDICES["contraste"].search(t[b:b + VOISINAGE]) or re.search(INDICES["contraste"].pattern + r"\W*$", t[:a]):
            continue
        trouves.append((a, b))
    return trouves


def cacher(texte: str, zones: list[tuple[int, int]]) -> str:
    t = unicodedata.normalize("NFC", texte)
    for a, b in reversed(zones):
        t = t[:a] + " " + t[b:]
    return t


def lire(satisfaction, texte: str) -> dict:
    """Satisfaction corrigée de l'ironie. `satisfaction` donne une probabilité pour chaque texte d'une liste."""
    p, zones = float(satisfaction([texte])[0]), compliments(texte)
    fige = INDICES["toujours"].search(nu(texte))  # « merci pour rien » se moque toujours
    if fige:
        return {"satisfait": min(p, .05), "ironie": True, "reste": None, "compliments": [fige.span()]}
    reste = cacher(texte, zones)
    q = float(satisfaction([reste])[0]) if zones and len(reste.split()) > 1 else None
    ironie = q is not None and q < SEUIL
    return {"satisfait": min(p, q) if ironie else p, "ironie": ironie, "reste": q, "compliments": zones}
