# VerbaSatisPyzer

Prédire si un client est satisfait à partir de son avis, et montrer quels mots ont compté.

**Essayer en ligne :** https://daguima2296.github.io/projets/verbasatispyzer.html

## Ce que j'ai corrigé
La première version (2023, formation Data Scientist DataScientest) retirait les mots vides avant l'entraînement, dont « ne » et « pas ». Le mot « pas » figure dans 32 % des avis bruts, mais dans 0,4 % des avis nettoyés : « je ne suis pas satisfait » devenait « satisfait ».

La version de 2026, réalisée avec l'aide de Claude :
- garde la négation et la rattache aux trois mots suivants (`pas non_satisfait`) ;
- retire les doublons avant de séparer entraînement et test ;
- apprend aussi sur les titres des avis, courts et directs ;
- remplace spaCy, Keras et TensorFlow par une régression logistique de 375 Ko.

## Résultats
Sur 6 969 avis jamais vus, avec le même découpage pour les deux recettes et avant allègement du vocabulaire :

| | Recette de 2023 | Version de 2026 |
|---|---|---|
| Avis bien classés | 91,2 % | 92,6 % |
| Clients insatisfaits repérés | 86,1 % | 92,3 % |

Répondre toujours « satisfait » donnerait 65,7 %. Le modèle allégé de ce dépôt obtient 92,4 % et 92,9 % sur un test plus large de 8 243 avis.

## Limites
- L'ironie lui échappe : « J'adore quand mon colis arrive en retard » est jugé satisfait.
- Les avis viennent de Trustpilot, pour quatre sites d'e-commerce, de 2018 à mars 2023. Ils ne représentent pas tous les clients.
- Les résultats reposent sur un seul découpage, qui a aussi servi à comparer les variantes.

## Lancer le projet
```
pip install -r requirements.txt
streamlit run app.py
pytest
python entrainer.py avis.csv
```
Les avis ne sont pas publiés, car ils contiennent des données personnelles.
