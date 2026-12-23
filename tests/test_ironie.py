import json
import subprocess

import joblib
import pytest

from verbasatispyzer.ironie import compliments, lire

lecteur = joblib.load("modeles/lecteur.joblib")
satisfaction = lambda t: lecteur.probas(t)[:, 1]


@pytest.mark.parametrize("avis", ["J'adore quand mon colis arrive en retard", "Bravo, trois semaines pour un colis vide", "Génial, il est cassé", "Merci pour rien", "Merci Amazon, colis jamais reçu"])
def test_les_compliments_moqueurs_sont_reperes(avis):
    r = lire(satisfaction, avis)
    assert r["ironie"] and r["satisfait"] < .5


@pytest.mark.parametrize("avis", ["Merci, livraison rapide", "Super produit, livré sans aucun retard, merci", "Bravo à toute l'équipe", "J'adore ce produit"])
def test_les_vrais_compliments_restent_des_compliments(avis):
    r = lire(satisfaction, avis)
    assert not r["ironie"] and r["satisfait"] > .5


def test_un_mais_annonce_une_nuance():
    assert compliments("Super, mais livré en retard") == []


@pytest.mark.parametrize("avis, content", [
    ("je suis méga contente vous êtes vraiment les meilleurs et des bons à rien !!!!!", False), ("Vous vous moquez du monde", False),
    ("Bonne communication, mais c'est de la poudre aux yeux", False), ("Pas mal du tout", True), ("Ce casque est une tuerie", True),
    ("Vous n'êtes pas des voleurs, merci", True), ("Je craignais des escrocs, tout est parfait", True),
    ("je suis méga contente! vous êtes des bons à rien :( .|.", False), ("super contente .|.", False), ("Livraison rapide 😡", False), ("Colis reçu 👍", True)])
def test_les_expressions_toutes_faites(avis, content):
    assert (lire(satisfaction, avis)["satisfait"] > .5) == content


def test_python_et_javascript_lisent_pareil():
    textes = [p["texte"] for p in json.load(open("tests/ironie.json", encoding="utf-8"))] + ["Super équipe de bons à rien", "Pas mal du tout", "Vous n'êtes pas des voleurs, merci", "Je craignais des escrocs, tout est parfait", "super contente .|.", "bon produit :("]
    code = """const L=require('./lecteur.js'),{creerIronie}=require('./ironie.js');
    const lire=L.creerLecteur(L.creerVecteurs(require('./modeles/vecteurs.json')),require('./modeles/lecteur.json')),f=creerIronie(lire,require('./verbasatispyzer/indices.json'));
    console.log(JSON.stringify(JSON.parse(process.argv[1]).map(t=>{const r=f(t);return [r.satisfait,r.ironie,r.compliments]})))"""
    js = json.loads(subprocess.run(["node", "-e", code, json.dumps(textes)], capture_output=True, text=True, check=True).stdout)
    for t, (p, ironie, zones) in zip(textes, js):
        r = lire(satisfaction, t)
        assert abs(r["satisfait"] - p) < .02 and r["ironie"] == ironie and [list(z) for z in r["compliments"]] == zones, t
