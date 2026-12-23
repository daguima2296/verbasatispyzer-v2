"""Deuxième étape : un lecteur qui connaît le sens des mots, pour juger ce qui reste d'un avis sans ses compliments.

    python -m spacy download fr_core_news_lg
    python entrainer_ironie.py avis.csv phrases.json

phrases.json : phrases courtes par sujet, celles du projet assistant-client.
"""
import json
import sys

import joblib
import numpy as np
import pandas as pd
import spacy
from sklearn.model_selection import train_test_split

from verbasatispyzer.ironie import compliments, lire
from verbasatispyzer.lecteur import Lecteur, Vecteurs, mots

def combiner(c: dict, n: int = 3000, graine: int = 0) -> list[tuple[str, int]]:
    """« Bravo, un carton vide » est une plainte, « Bravo, livré en deux jours » un vrai compliment.

    Le même éloge ouvre les deux : le modèle apprend que c'est la suite qui décide.
    """
    alea, sortie = np.random.default_rng(graine), set()
    while len(sortie) < n:
        y = int(alea.integers(2))
        fait, eloge = str(alea.choice(c["joies" if y else "plaintes"])), str(alea.choice(c["compliments"]))
        forme = alea.integers(5)
        sortie.add((f"{eloge}, {fait}" if forme < 2 else f"{eloge} ! {fait.capitalize()}" if forme == 2 else f"{fait.capitalize()}. {eloge} !" if forme == 3 else fait.capitalize(), y))
        if forme == 4 and len(sortie) >= n - 5:
            break
    return sorted(sortie)


if __name__ == "__main__":
    avis = pd.read_csv(sys.argv[1]).dropna(subset=["commentaire"]).drop_duplicates("commentaire")
    avis["satisfait"] = (avis.note >= 4).astype(int)
    train, test = train_test_split(avis, test_size=.2, random_state=42, stratify=avis.satisfait)
    courtes = [(p, int(s == "satisfait")) for s, l in json.load(open(sys.argv[2], encoding="utf-8")).items() if s != "autre" for p in l]
    melees = combiner(json.load(open("combinaisons.json", encoding="utf-8")))
    voc = spacy.load("fr_core_news_lg", exclude=["parser", "ner", "tagger", "morphologizer", "lemmatizer", "attribute_ruler"]).vocab
    cles = [(voc.strings[k], r) for k, r in voc.vectors.key2row.items()]
    v = Vecteurs(list(train.commentaire), {m for p, _ in courtes + melees for m in mots(p)}, [m for m, _ in cles], voc.vectors.data[[r for _, r in cles]])
    poids = np.r_[np.where(train.satisfait == 1, .75, 1.5), np.full(len(courtes), 3), np.full(len(melees), 1.)]
    lecteur = Lecteur(v, 8000, 8000).apprendre([*train.commentaire, *(p for p, _ in courtes + melees)], [*train.satisfait, *(y for _, y in courtes + melees)], poids, C=2)
    joblib.dump(lecteur, "modeles/lecteur.joblib", compress=3)
    for nom, objet in (("vecteurs", v), ("lecteur", lecteur)):
        json.dump(objet.exporter(), open(f"modeles/{nom}.json", "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))

    satisfaction = lambda t: lecteur.probas(t)[:, 1]
    p, vrai = satisfaction(list(test.commentaire)), test.satisfait.to_numpy()
    r = [lire(satisfaction, t) if compliments(t) else None for t in test.commentaire]
    ironie = np.array([bool(x and x["ironie"]) for x in r])
    apres = (p > .5) & ~ironie
    res = {"avis_test": len(test), "bien_classes": round(float((apres == vrai).mean()), 4), "insatisfaits_reperes": round(float((~apres[vrai == 0]).mean()), 4),
           "sans_ironie_bien_classes": round(float(((p > .5) == vrai).mean()), 4), "avis_signales": int(ironie.sum()), "dont_mecontents": int((vrai[ironie] == 0).sum())}
    ancien = joblib.load("modeles/satisfaction.joblib")
    for y, nom in ((1, "ironiques"), (0, "sinceres")):
        l = [x["texte"] for x in json.load(open("tests/ironie.json", encoding="utf-8")) if x["ironie"] == y]
        z = [lire(satisfaction, t) for t in l]
        res[nom] = {"n": len(l), "avant": int(sum((ancien.predict(l) == 0) == y)), "apres": int(sum((x["satisfait"] < .5) == y for x in z)), "signalees": sum(x["ironie"] for x in z)}
        print(*[(t, round(x["satisfait"], 2), x["ironie"]) for t, x in zip(l, z) if (x["satisfait"] < .5) != y or x["ironie"] != y], sep="\n")
    json.dump(res, open("resultats_ironie.json", "w"), indent=1)
    print(res)
