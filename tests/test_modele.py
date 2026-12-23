import joblib
import pytest

from verbasatispyzer.texte import decouper


def test_la_negation_est_gardee():
    assert decouper("Je ne suis pas satisfait") == ["je", "ne", "suis", "pas", "non_satisfait"]


def test_la_ponctuation_arrete_la_negation():
    assert decouper("Aucun retard, parfait") == ["aucun", "non_retard", "parfait"]


@pytest.mark.parametrize("avis, attendu", [
    ("Je ne recommande pas", 0), ("Pas content du tout", 0), ("Jamais reçu mon colis", 0), ("Je ne suis pas satisfait", 0),
    ("Je n'ai pas été déçue, je recommande", 1), ("Aucun retard, tout est parfait", 1), ("Livraison rapide, rien à redire", 1)])
def test_phrases_types(avis, attendu):
    assert joblib.load("modeles/satisfaction.joblib").predict([avis])[0] == attendu
