# Bytou

Jeu de type Tamagotchi en **console**, sur le thème de la cybersécurité.
Projet SAE S1 – EPITA.

Vous adoptez **Bytou**, un petit virus informatique apprivoisé. Il faut lui donner
des fichiers à avaler, jouer avec lui, vider son cache, le mettre en veille pour
recharger sa batterie et lancer l'antivirus quand il attrape un bug. Si vous le
négligez, son intégrité tombe à 0 et c'est l'écran
« Bytou.exe a cessé de fonctionner ».

```
 .----------.
{| [o o]    |}
 |   \__/   |
 '----------'
   /      \
```

## Le jeu en bref

Bytou a **cinq statistiques**, toutes des entiers entre 0 et 100 :

| Statistique | 0 | 100 |
|---|---|---|
| Données | rassasié | affamé |
| Batterie | à plat | chargée |
| Humeur | déprimé | ravi |
| Mémoire | saturée | libre |
| Intégrité | **supprimé** | parfaite |

Attention : **Données** est la seule statistique où une valeur haute est mauvaise.

Chaque action acceptée fait passer **un tour**, et un tour fait vieillir Bytou.
Il évolue avec l'âge : **Bit** (0-4) → **Octet** (5-49) → **Script** (50-149) →
**Programme** (150-399) → **Legacy** (400+, intégrité plafonnée à 70). Chaque
stade a son propre dessin ASCII, avec une variante selon son état (content,
triste, affamé, en veille, bugué).

## Les sept actions

| # | Action | Effet |
|---|---|---|
| 1 | **Nourrir** | vous choisissez un fichier : `.txt`, `.jpg`, `.mp3` ou `.exe`. Chacun a des effets différents, et le `.exe` a 40 % de risque de donner un **bug** |
| 2 | **Jouer** | mini-jeu « deviner le mot de passe » : un mot de 4 lettres, 3 essais, indice « N lettres bien placées » |
| 3 | **Nettoyer le cache** | la mémoire repasse à 100 |
| 4 | **Mode veille / réveil** | seul moyen de recharger la batterie |
| 5 | **Lancer l'antivirus** | soigne le bug |
| 6 | **Ne rien faire** | laisse passer un tour |
| 7 | **Sauvegarder et quitter** | écrit `save.json` |

Bytou en veille refuse d'être nourri, de jouer, d'être nettoyé ou soigné :
il faut d'abord le réveiller. Une action refusée **ne fait pas passer de tour**.

Jouer n'est pas optionnel : sans mini-jeu, l'humeur descend inexorablement et
Bytou finit par mourir de déprime.

## Prérequis

- **Python 3** (testé avec Python 3.12)
- **Aucune bibliothèque externe** : uniquement la bibliothèque standard
  (`json`, `os`, `random`, `unittest`)
- Fonctionne dans **PowerShell sous Windows**, ainsi que sous Linux et macOS

## Lancer le jeu

Depuis le dossier du projet :

```powershell
python main.py
```

Au premier lancement, le jeu demande un nom pour votre virus. S'il existe un
fichier `save.json`, la partie est rechargée automatiquement.

L'écran est effacé à chaque tour pour donner l'effet d'une fenêtre fixe, et les
barres de statistiques sont colorées en vert / orange / rouge.

Pour quitter, choisissez l'action **7** (la partie est alors sauvegardée).
`Ctrl+C` quitte aussi proprement, mais **sans** sauvegarder.

## Lancer les tests

Depuis le dossier du projet :

```powershell
python -m unittest discover -s tests
```

Pour voir le détail de chaque test :

```powershell
python -m unittest discover -s tests -v
```

Les tests couvrent le bornage des statistiques, les actions refusées en veille,
les effets de chaque type de fichier, le bug et l'antivirus, les stades
d'évolution, la mort, la sauvegarde (y compris fichier absent, corrompu et
valeurs hors bornes), le mini-jeu et la validation des saisies.

## La sauvegarde

L'état de la partie est écrit dans `save.json`, à côté de `main.py`.

- fichier **absent** → nouvelle partie
- fichier **corrompu** → message d'erreur puis nouvelle partie, sans plantage
- **valeurs hors bornes** → ramenées entre 0 et 100
- Bytou **meurt** → le fichier est supprimé : une partie perdue ne se recharge pas

## Organisation des fichiers

| Fichier | Rôle |
|---|---|
| `main.py` | point d'entrée : boucle de jeu, lecture et validation des saisies |
| `pet.py` | la classe `Bytou` : statistiques, bornage, actions, passage des tours, stades. **Aucun affichage, aucune saisie** |
| `display.py` | tout l'affichage console : effacement d'écran, barres ANSI, dessins ASCII, menu, écran de fin |
| `save.py` | sauvegarde et chargement `save.json`, avec validation de chaque valeur |
| `minigame.py` | le mini-jeu « deviner le mot de passe » |
| `tests/test_pet.py` | les tests de validation (`unittest`) |
| `SPECS.md` | les spécifications fonctionnelles détaillées |

Les règles du jeu sont toutes dans `pet.py`, qui n'affiche rien et ne lit rien :
c'est ce qui permet de tester l'intégralité du jeu sans écran ni clavier.
