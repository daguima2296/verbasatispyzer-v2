"""Lire une phrase de trois façons : le sens des mots, les mots eux-mêmes, et leurs morceaux.

1. Le sens : moyenne des vecteurs fastText français (spaCy, fr_core_news_lg). « énervée » est proche de « furieuse ».
2. Les mots et les couples de mots (TF-IDF) : « pas reçu » n'est pas « reçu ».
3. Les morceaux de 3 à 5 lettres (TF-IDF) : « rembourcement » ressemble à « remboursement ».
Une régression logistique réunit les trois. lecteur.js refait exactement les mêmes calculs dans le navigateur.
"""
import base64
import re
import unicodedata
from collections import Counter

import numpy as np
import scipy.sparse as sp
from sklearn.decomposition import PCA
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression

DIM, P_SENS, P_MOTS, P_MORCEAUX, AMORTI = 100, 2, 1, 1.5, .15


def nu(t: str) -> str:
    t = unicodedata.normalize("NFD", t.lower().replace("œ", "oe").replace("æ", "ae"))
    return "".join(c for c in t if not unicodedata.combining(c))


def mots(t: str) -> list[str]:
    return re.findall(r"[a-z]{2,}", nu(t))


class Vecteurs:
    """Le sens de chaque mot, ramené à 100 nombres entre -127 et 127 pour tenir dans une page web."""

    def __init__(self, textes: list[str], obligatoires: set[str], mots_spacy: list[str], matrice: np.ndarray, frequents: int = 12_000):
        rang = {}
        for i, m in enumerate(mots_spacy):  # du plus fréquent au plus rare
            n = nu(m)
            if re.fullmatch("[a-z]{2,}", n):
                rang.setdefault(n, i)
        vus = Counter(m for t in textes for m in set(mots(t)))
        self.voc = sorted({m for m, n in vus.items() if n >= 5 and m in rang} | {m for m in obligatoires if m in rang} | set(list(rang)[:frequents]))
        x = np.array([matrice[rang[m]] for m in self.voc])
        x = PCA(DIM, random_state=0).fit_transform(x / np.linalg.norm(x, axis=1, keepdims=True).clip(1e-9))
        x /= np.abs(x).max(axis=1, keepdims=True)
        self.q = np.round(x * 127).astype(np.int8)
        idf = np.array([np.log((len(textes) + 1) / (vus.get(m, 0) + 30)) for m in self.voc])
        self.idf = np.round(idf / idf.max(), 3)
        self.vus = [vus.get(m, 0) for m in self.voc]
        self.place = {m: i for i, m in enumerate(self.voc)}
        e = self.q.astype(float)
        self.e = e / np.linalg.norm(e, axis=1, keepdims=True)

    def sens(self, textes) -> np.ndarray:
        o = np.zeros((len(textes), DIM))
        for i, t in enumerate(textes):
            k = [self.place[m] for m in mots(t) if m in self.place]
            if k:
                v = (self.e[k] * self.idf[k, None]).sum(0)
                o[i] = v / np.sqrt(v @ v + AMORTI)
        return o

    def exporter(self) -> dict:
        return {"dim": DIM, "amorti": AMORTI, "mots": " ".join(self.voc), "idf": [float(x) for x in self.idf], "vus": self.vus, "q": base64.b64encode(self.q.tobytes()).decode()}


class Lecteur:
    def __init__(self, vecteurs: Vecteurs, n_mots: int = 4000, n_morceaux: int = 6000):
        self.v = vecteurs
        self.tm = TfidfVectorizer(tokenizer=mots, token_pattern=None, lowercase=False, ngram_range=(1, 2), min_df=3, max_features=n_mots, sublinear_tf=True)
        self.tc = TfidfVectorizer(analyzer="char_wb", preprocessor=nu, ngram_range=(3, 5), min_df=3, max_features=n_morceaux, sublinear_tf=True)

    def traits(self, textes):
        return sp.hstack([sp.csr_matrix(self.v.sens(textes) * P_SENS), self.tm.transform(textes) * P_MOTS, self.tc.transform(textes) * P_MORCEAUX]).tocsr()

    def apprendre(self, textes, cibles, poids, reference=None, C=3):
        reference = reference or textes
        self.tm.fit(reference), self.tc.fit(reference)
        self.reg = LogisticRegression(C=C, max_iter=1500).fit(self.traits(textes), cibles, sample_weight=poids)
        return self

    def probas(self, textes):
        return self.reg.predict_proba(self.traits(textes))

    def exporter(self) -> dict:
        w, k = self.reg.coef_, [P_SENS, P_MOTS, P_MORCEAUX]
        a, b = DIM, DIM + len(self.tm.vocabulary_)
        table = lambda t, d, c: {m: [round(float(t.idf_[i]), 2)] + [round(float(x) * c, 2) for x in w[:, d + i]] for m, i in t.vocabulary_.items() if np.abs(w[:, d + i]).max() * c > .02 or True}
        return {"classes": [str(c) for c in self.reg.classes_], "biais": [round(float(x), 4) for x in self.reg.intercept_],
                "sens": [[round(float(x) * k[0], 3) for x in l[:a]] for l in w], "mots": table(self.tm, a, k[1]), "morceaux": table(self.tc, b, k[2])}
