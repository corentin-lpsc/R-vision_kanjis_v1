# Kanji quotidiens

Petit programme en Python pour apprendre les kanji au rythme de 5 par jour, dans l'ordre des niveaux du JLPT (N5, puis N4, N3, N2, N1), avec un suivi de progression et des révisions.

## Fonctionnalités

- **Apprendre** : 5 nouveaux kanji par session, avec on'yomi, kun'yomi, sens et 10 mots courants (écriture, lecture en kana, définition en anglais).
- **Réviser** : 5 kanji déjà vus, tirés au hasard. Les moins maîtrisés reviennent plus souvent.
- **Réviser à partir des lectures** : on te donne le on'yomi et le kun'yomi, tu retrouves le kanji.
- **Images** : chaque kanji est généré en image (police Klee One, proche de l'écriture manuscrite scolaire) et s'ouvre automatiquement, pour pouvoir le recopier sur un cahier.
- **Progression** : chaque kanji a un score de maîtrise de 0 à 100 %, sauvegardé dans `progress.json`.

## Installation

Il faut Python 3.8 ou plus récent.

```bash
git clone <URL-DU-DEPOT>
cd <NOM-DU-DEPOT>
pip install -r requirements.txt
```

## Préparer les données

Les données viennent de l'API gratuite [kanjiapi.dev](https://kanjiapi.dev). À faire une seule fois :

```bash
python3 fetch_kanji.py
python3 fetch_words.py 5
```

La première commande crée `kanji.json` (quelques minutes). La seconde ajoute les mots du niveau N5. Avant d'attaquer un niveau suivant, lance la même commande avec son numéro : `python3 fetch_words.py 4`, puis `3`, `2`, `1`.

Sous Windows, remplace `python3` par `python` si nécessaire.

## Utilisation

Lance le programme depuis le dossier du projet :

```bash
python3 daily.py
```

Puis choisis un mode :

```
1 = apprendre de nouveaux kanji
2 = réviser des kanji
3 = réviser à partir des lectures (on / kun)
```

Dans les modes de révision, tu notes chaque kanji de 0 à 5 après avoir vu la réponse.

## Calcul du score

Un nouveau kanji démarre à 15 %. À chaque révision, avec une note $n \in \{0, \dots, 5\}$ et un score actuel $s$ :

$$s \leftarrow \min\left(100,\; s + 1 + 2{,}8\,n\right)$$

Une note de 0 ajoute donc 1 point, une note de 5 en ajoute 15. Pour le tirage des révisions, la probabilité de choisir un kanji est proportionnelle à $101 - s$.

## Limites connues

- Les niveaux N5 à N1 ne sont pas officiels : le JLPT ne publie plus de liste de kanji depuis 2010. Les niveaux viennent de listes reconstruites par la communauté.
- Les mots sont triés par fréquence dans la presse japonaise, donc certains sont peu utiles pour un débutant.
- Les définitions sont en anglais.

## Crédits et licences

- Données : [kanjiapi.dev](https://kanjiapi.dev), basé sur KANJIDIC2 et JMdict (EDRDG).
- Police : [Klee One](https://fonts.google.com/specimen/Klee+One), sous licence SIL Open Font License (voir `Klee_One/OFL.txt`).
- Code : licence MIT (voir `LICENSE`).