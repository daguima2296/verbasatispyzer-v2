# VerbaSatisPyzer

Prédire si un client est satisfait à partir de son avis, et montrer quels mots ont compté.

**Essayer en ligne :** https://daguima2296.github.io/projets/verbasatispyzer.html

## Ce que j'ai corrigé
La première version (2023, formation Data Scientist DataScientest) retirait les mots vides avant l'entraînement, dont « ne » et « pas ». Le mot « pas » figure dans 32 % des avis bruts, mais dans 0,4 % des avis nettoyés : « je ne suis pas satisfait » devenait « satisfait ».

La version de 2026 :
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

## L'ironie
« Bravo, trois semaines pour un colis vide » : le programme cache le compliment et relit le reste. S'il ne reste qu'une plainte, le compliment se moquait. Un « mais » entre les deux annonce une nuance, pas une moquerie.

Certaines expressions se lisent d'un bloc : « bons à rien » n'est pas un compliment, « pas mal du tout » en est un. Une liste les repère avant le modèle. Sur les avis de test, l'expression donne la bonne réponse 843 fois sur 873.

Les smileys comptent aussi, avec le poids observé dans les avis : 😡 accompagne toujours un client mécontent, « :( » trois fois sur quatre.

Pour bien juger ce reste, souvent très court, un second lecteur connaît le sens des mots :
- **vecteurs de mots fastText français** de [spaCy](https://spacy.io/models/fr) (`fr_core_news_lg`, licence CC0), réduits à 100 dimensions ;
- **TF-IDF** sur les mots et les morceaux de mots ;
- **régression logistique**, entraînée sur les avis, des phrases courtes et 3 000 combinaisons « compliment + plainte » ou « compliment + bonne nouvelle ».

Résultats :
- 60 phrases jamais vues : 47 bien classées, contre 42 pour le modèle précédent. Sur les 30 ironiques, 24 contre 17 ; sur les 30 sincères, 23 contre 25.
- L'ironie est nommée 18 fois sur 30, avec 2 fausses alertes sur 30.
- Sur 8 243 avis de test, 94 sont signalés, dont 79 viennent de clients mécontents. Le score global reste stable : 91,8 % d'avis bien classés, contre 92,4 %.

## Limites
- Il manque encore les moqueries sans mot de plainte : « Toujours aussi ponctuels, quatre jours après la date ».
- Les phrases ironiques de contrôle ont été écrites pour ce projet, par une seule lecture.
- Les avis viennent de Trustpilot, pour quatre sites d'e-commerce, de 2018 à mars 2023. Ils ne représentent pas tous les clients.
- Les résultats reposent sur un seul découpage, qui a aussi servi à comparer les variantes.

## Lancer le projet
```
pip install -r requirements.txt
streamlit run app.py
pytest
python entrainer.py avis.csv
python -m spacy download fr_core_news_lg
python entrainer_ironie.py avis.csv phrases.json
```
Les avis ne sont pas publiés, car ils contiennent des données personnelles.
