"""Note la lecture de l'ironie sur 80 phrases écrites après coup : 40 ironiques, 40 sincères."""
import json

import joblib

from verbasatispyzer.ironie import lire

if __name__ == "__main__":
    modele, phrases = joblib.load("modeles/satisfaction.joblib"), json.load(open("tests/ironie.json", encoding="utf-8"))
    for vrai, nom in ((1, "ironiques"), (0, "sincères")):
        r = [(p["texte"], lire(modele, p["texte"]), modele.predict_proba([p["texte"]])[0, 1]) for p in phrases if p["ironie"] == vrai]
        print(nom, len(r), "| bien classées avant", sum((p > .5) != vrai for _, _, p in r), "après", sum((x["satisfait"] > .5) != vrai for _, x, _ in r), "| signalées ironiques", sum(x["ironie"] for _, x, _ in r))
        for t, x, p in r:
            if (x["satisfait"] > .5) == bool(vrai) or x["ironie"] != bool(vrai):
                print("  ", round(p, 2), "->", round(x["satisfait"], 2), x["ironie"], x["reste"] and round(x["reste"], 2), t)
