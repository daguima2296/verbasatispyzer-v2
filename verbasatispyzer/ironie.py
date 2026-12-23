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


def expressions(nom: str, texte: str, niees: bool = False) -> list[tuple[int, int]]:
    """Les expressions toutes faites, ou celles qui sont niées : « vous n'êtes pas des voleurs »."""
    t = nu(texte)
    return [m.span() for m in INDICES[nom].finditer(t) if bool(INDICES["niee"].search(t[:m.start()])) == niees]


def cacher(texte: str, zones: list[tuple[int, int]]) -> str:
    t = unicodedata.normalize("NFC", texte)
    for a, b in reversed(zones):
        t = t[:a] + " " + t[b:]
    return t


def lire(satisfaction, texte: str) -> dict:
    """La lecture complète : les mots, puis les smileys, avec le poids observé dans les vrais avis."""
    r, t = lire_mots(satisfaction, texte), unicodedata.normalize("NFC", texte)
    fache, triste, joyeux = ([m.span() for m in INDICES["smiley_" + k].finditer(t)] for k in ("fache", "triste", "joyeux"))
    p = r["satisfait"]
    if fache:  # presque toujours un client mécontent, même après un compliment
        return {**r, "satisfait": min(p, .05), "ironie": r["ironie"] or p > .5, "smileys": sorted(fache + triste)}
    if triste or joyeux and not r["ironie"] and "insultes" not in r:
        cote = p / max(1 - p, 1e-9) * (.2 if triste else 5)
        return {**r, "satisfait": cote / (1 + cote), "smileys": triste or joyeux}
    return r


def lire_mots(satisfaction, texte: str) -> dict:
    """Satisfaction corrigée de l'ironie. `satisfaction` donne une probabilité pour chaque texte d'une liste."""
    p, zones = float(satisfaction([texte])[0]), compliments(texte)
    fige = INDICES["toujours"].search(nu(texte))  # « merci pour rien » se moque toujours
    if fige:
        return {"satisfait": min(p, .05), "ironie": True, "reste": None, "compliments": [fige.span()]}
    insultes = expressions("insulte", texte)
    if insultes:  # « bons à rien » : lus un par un, « bons » serait un compliment
        reste = cacher(texte, insultes)
        aimable = len(reste.split()) > 1 and float(satisfaction([reste])[0]) > .5 and not INDICES["contraste"].search(nu(texte))
        return {"satisfait": min(p, .05), "ironie": aimable, "reste": None, "compliments": zones if aimable else [], "insultes": insultes}
    tournures = expressions("faux_negatif", texte)
    if tournures:  # « pas mal du tout » : un compliment qui en a l'air du contraire
        reste = cacher(texte, tournures)
        if len(reste.split()) < 5 or float(satisfaction([reste])[0]) > .35:
            return {"satisfait": max(p, .9), "ironie": False, "reste": None, "compliments": [], "tournures": tournures}
    ecartees = expressions("insulte", texte, niees=True)
    if ecartees and not zones:  # « je craignais des escrocs » n'accuse personne
        p = max(p, float(satisfaction([cacher(texte, ecartees)])[0]))
    reste = cacher(texte, zones)
    q = float(satisfaction([reste])[0]) if zones and len(reste.split()) > 1 else None
    ironie = q is not None and q < SEUIL
    return {"satisfait": min(p, q) if ironie else p, "ironie": ironie, "reste": q, "compliments": zones}
