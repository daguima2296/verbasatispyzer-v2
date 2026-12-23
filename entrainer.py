"""Entraîne et évalue le modèle. Usage : python entrainer.py avis.csv
Colonnes attendues : commentaire, note (1 à 5), titre_commentaire (facultatif)."""
import sys
from pathlib import Path

import joblib
import pandas as pd
from sklearn.metrics import classification_report
from sklearn.model_selection import train_test_split

from verbasatispyzer.modele import creer_modele

avis = pd.read_csv(sys.argv[1]).dropna(subset=["commentaire"])
avis["satisfait"] = (avis.note >= 4).astype(int)
uniques = avis.drop_duplicates("commentaire")  # avant la séparation, sinon des doublons fuient dans le test
train, test = train_test_split(uniques, test_size=.2, random_state=42, stratify=uniques.satisfait)

donnees = train[["commentaire", "satisfait"]]
if "titre_commentaire" in avis:  # les titres apprennent au modèle à lire des phrases courtes
    titres = train[["titre_commentaire", "satisfait"]].dropna().rename(columns={"titre_commentaire": "commentaire"})
    titres = titres[~titres.commentaire.isin(test.commentaire)].drop_duplicates()
    donnees = pd.concat([donnees, titres])

modele = creer_modele().fit(donnees.commentaire, donnees.satisfait)
print(classification_report(test.satisfait, modele.predict(test.commentaire), target_names=["insatisfait", "satisfait"], digits=3))
Path("modeles").mkdir(exist_ok=True)
joblib.dump(modele, "modeles/satisfaction.joblib", compress=3)
