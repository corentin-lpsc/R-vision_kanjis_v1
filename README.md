# Kanji quotidiens

Petit programme en Python, avec une interface graphique, pour apprendre les kanji au rythme de 5 par jour, dans l'ordre des niveaux du JLPT (N5, puis N4, N3, N2, N1), avec un suivi de progression et des révisions.

## Fonctionnalités

- **Apprendre** : 5 nouveaux kanji par session, avec on'yomi, kun'yomi, sens et 10 mots courants (écriture, lecture en kana, définition en anglais).
- **Réviser** : 5 kanji déjà vus, tirés au hasard. Les moins maîtrisés reviennent plus souvent. Les 10 mots associés sont affichés avec la réponse.
- **Réviser à partir des lectures** : on te donne le on'yomi et le kun'yomi, tu retrouves le kanji.
- **Révision mixte** : 20 kanji par session. Pour chacun, le type de question est tiré au sort : on te donne les lectures et tu retrouves le kanji (2 chances sur 5), on te donne le kanji et tu retrouves les lectures (2 chances sur 5), ou on te donne seulement le sens et tu retrouves le kanji et les lectures (1 chance sur 5).
- **Tracé animé** : un bouton « Voir le tracé » dessine le kanji trait par trait, dans l'ordre.
- **Police manuscrite** : les kanji sont affichés avec Klee One, proche de l'écriture scolaire, pour les recopier facilement sur un cahier.
- **Progression** : chaque kanji a un score de maîtrise de 0 à 100 %, sauvegardé dans `progress.json`.
- **Zoom** : `Ctrl` + `+` / `Ctrl` + `-` pour agrandir ou réduire l'interface, `Ctrl` + `0` pour revenir à la taille normale.

## Installation

Il faut Python 3.8 ou plus récent, avec Tkinter.

- **Windows** : Tkinter est inclus dans l'installateur de python.org.
- **Linux (Ubuntu / Debian)** : `sudo apt install python3-tk python3-pil.imagetk`. Les noms de paquets peuvent varier selon la distribution.

```bash
git clone <URL-DU-DEPOT>
cd <NOM-DU-DEPOT>
pip install -r requirements.txt
```

Remarque : avec Python installé via conda, Tkinter peut avoir un rendu de texte pixellisé et sans polices japonaises. Dans ce cas, utilise le Python du système.

## Préparer les données

À faire une seule fois, depuis le dossier du projet.

**1. Kanji, lectures et mots** (API gratuite [kanjiapi.dev](https://kanjiapi.dev)) :

```bash
python3 fetch_kanji.py
python3 fetch_words.py 5
```

La première commande crée `kanji.json` (quelques minutes). La seconde ajoute les mots du niveau N5. Quand tu arrives à la fin d'un niveau, le programme te le signale et refuse de continuer tant que les mots du niveau suivant ne sont pas récupérés : il suffit alors de lancer la commande qu'il affiche (`python3 fetch_words.py 4`, puis `3`, `2`, `1`).

**2. Tracés** ([KanjiVG](http://kanjivg.tagaini.net)) :

```bash
git clone --depth 1 https://github.com/KanjiVG/kanjivg.git
```

Sans ce dossier, le programme fonctionne mais le tracé animé n'est pas disponible.

Sous Windows, remplace `python3` par `python` si nécessaire.

## Utilisation

```bash
python3 daily.py
```

Un menu propose les 4 modes. Dans les modes de révision, tu affiches la réponse (bouton, ou touche Entrée), puis tu notes chaque kanji de 0 à 5 (boutons, ou touches 0 à 5).

## Calcul du score

Un nouveau kanji démarre à 15 %. À chaque révision, avec une note $n \in \{0, \dots, 5\}$ et un score actuel $s$ :

$$s \leftarrow \min\left(100,\; s + 2{,}4\,n\right)$$

Une note de 0 n'ajoute rien, une note de 5 ajoute 12 points. Pour le tirage des révisions, la probabilité de choisir un kanji est proportionnelle à $101 - s$.

## Limites connues

- Les niveaux N5 à N1 ne sont pas officiels : le JLPT ne publie plus de liste de kanji depuis 2010. Les niveaux viennent de listes reconstruites par la communauté.
- Les mots sont triés par fréquence dans la presse japonaise, donc certains sont peu utiles pour un débutant.
- Les définitions sont en anglais.
- Les mots sont triés par fréquence d'usage (bibliothèque `wordfreq`), après filtrage des entrées rares du dictionnaire. Le classement n'est pas parfait : quelques mots rares, techniques ou des noms de lieux peuvent apparaître.

## Crédits et licences

- Données : [kanjiapi.dev](https://kanjiapi.dev), basé sur KANJIDIC2 et JMdict (EDRDG).
- Tracés : [KanjiVG](http://kanjivg.tagaini.net) (Ulrich Apel), licence CC BY-SA 3.0. Ces fichiers ne sont pas inclus dans ce dépôt, ils sont téléchargés séparément.
- Police : [Klee One](https://fonts.google.com/specimen/Klee+One), sous licence SIL Open Font License (voir `Klee_One/OFL.txt`).
- Code : licence MIT (voir `LICENSE`).
- Fréquences des mots : [wordfreq](https://github.com/rspeer/wordfreq), utilisé uniquement par `fetch_words.py`.