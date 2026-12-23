"""TF-IDF et régression logistique : simple, rapide, explicable."""
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline, make_pipeline

from .texte import decouper


def creer_modele() -> Pipeline:
    return make_pipeline(
        TfidfVectorizer(tokenizer=decouper, token_pattern=None, lowercase=False,
                        sublinear_tf=True, ngram_range=(1, 2), min_df=5, max_features=20_000),
        # Classes équilibrées : on ne veut pas rater les clients insatisfaits, minoritaires
        LogisticRegression(C=4, max_iter=3000, class_weight="balanced"))


def expliquer(modele: Pipeline, avis: str, n: int = 8) -> list[tuple[str, float]]:
    """Les n mots qui pèsent le plus. Positif : vers « satisfait »."""
    vect, reg = modele[0], modele[1]
    x = vect.transform([avis]).tocoo()
    noms = vect.get_feature_names_out()
    poids = [(noms[c].replace("non_", "pas ", 1) if noms[c].startswith("non_") else noms[c], v * reg.coef_[0][c])
             for c, v in zip(x.col, x.data)]
    return sorted(poids, key=lambda p: -abs(p[1]))[:n]
