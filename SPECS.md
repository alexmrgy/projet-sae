# Pet Life – Spécifications fonctionnelles

Projet SAE S1 – EPITA
Langage : Python 3 (mode console)

---

## 1. Présentation

Pet Life est un jeu de simulation en console inspiré des Tamagotchis. Le joueur adopte une créature virtuelle et doit s'en occuper (la nourrir, jouer avec elle, la laver, la soigner, la faire dormir) pour qu'elle grandisse en bonne santé. Si elle est négligée, sa santé baisse et elle peut mourir.

---

## 2. Paramètres d'entrée

### 2.1 Saisies du joueur

| Paramètre | Type | Valeurs possibles | Cas particuliers |
|---|---|---|---|
| Nom de la créature | texte | 1 à 15 caractères | nom vide → redemandé ; nom trop long → tronqué ou redemandé ; espaces seuls → refusés |
| Choix d'action (menu) | entier | 1 à 7 | lettre, nombre hors menu, saisie vide → message d'erreur, aucun tour ne passe |
| Confirmation (quitter, nouvelle partie) | texte | `o` / `n` | toute autre saisie → redemandée |

### 2.2 Statistiques de la créature

Toutes les statistiques sont des entiers **bornés entre 0 et 100**.

| Statistique | Valeur de départ | Signification | 0 = | 100 = |
|---|---|---|---|---|
| Faim | 20 | besoin de manger | rassasiée | affamée |
| Énergie | 80 | fatigue | épuisée | en pleine forme |
| Humeur | 70 | bonheur | triste | très heureuse |
| Propreté | 80 | hygiène | sale | propre |
| Santé | 100 | état général | morte | en parfaite santé |

Autres paramètres :

| Paramètre | Type | Valeurs |
|---|---|---|
| Âge | entier (en tours) | 0 → ∞ |
| Stade de vie | dérivé de l'âge | Œuf, Bébé, Enfant, Adulte, Ancien |
| Endormie | booléen | vrai / faux |
| Malade | booléen | vrai / faux |

### 2.3 Fichier de sauvegarde

| Paramètre | Format | Cas particuliers |
|---|---|---|
| `save.json` | JSON | absent → nouvelle partie ; corrompu ou illisible → message d'erreur et nouvelle partie ; valeurs hors bornes → ramenées entre 0 et 100 |

---

## 3. Le temps

Le jeu fonctionne **au tour par tour** : chaque action du joueur fait passer **1 tour = 1 heure dans le jeu**.

Choix justifié par la faisabilité : un temps réel continu demanderait du multithreading ou une interface non bloquante, ce qui est complexe en console pour le temps imparti. Le tour par tour est simple, testable et prévisible.

---

## 4. Relations entre paramètres

### 4.1 Évolution automatique à chaque tour (relations linéaires)

| Statistique | Évolution par tour (éveillée) | Évolution par tour (endormie) |
|---|---|---|
| Faim | +5 | +2 |
| Énergie | −4 | +10 |
| Humeur | −3 | 0 |
| Propreté | −3 | −1 |

### 4.2 Effet des actions du joueur

| Action | Effets | Conditions |
|---|---|---|
| 1. Nourrir | Faim −30, Propreté −5 | impossible si endormie ; si Faim = 0 → refuse de manger, Humeur −5 |
| 2. Jouer | Humeur +20, Énergie −15, Faim +10 | impossible si endormie ou si Énergie < 15 |
| 3. Laver | Propreté = 100, Humeur −5 | impossible si endormie |
| 4. Dormir / Réveiller | bascule l'état endormi | se réveille seule quand Énergie = 100 |
| 5. Soigner | Malade = faux, Humeur −10 | utile seulement si malade |
| 6. Ne rien faire | fait passer un tour | — |
| 7. Sauvegarder et quitter | écrit `save.json` | — |

### 4.3 Relations conditionnelles (santé)

La santé dépend des autres statistiques (relations à seuils) :

- Faim > 80 → Santé −5 par tour
- Propreté < 20 → chance de tomber malade (20 % par tour)
- Malade → Santé −8 par tour
- Énergie = 0 → la créature s'endort de force, Santé −5
- Humeur < 20 → Santé −2 par tour
- Toutes les stats « dans le vert » (Faim < 50, Énergie > 30, Humeur > 50, Propreté > 50, non malade) → Santé +3 par tour

### 4.4 Invariants

- Toute statistique reste toujours comprise entre 0 et 100 (bornage après chaque modification).
- L'âge ne fait qu'augmenter.
- Si Santé = 0, la créature est morte : la partie se termine, plus aucune action n'est possible.
- Une créature endormie ne peut ni manger, ni jouer, ni être lavée.

---

## 5. Stades de vie et ordres de grandeur

| Stade | Âge (tours) | Particularité |
|---|---|---|
| Œuf | 0 – 4 | aucune action possible sauf attendre ; éclot au tour 5 |
| Bébé | 5 – 49 | la faim monte 1,5× plus vite |
| Enfant | 50 – 149 | évolution normale |
| Adulte | 150 – 399 | l'énergie baisse 1,5× moins vite |
| Ancien | 400+ | santé max limitée à 70 |

Ordres de grandeur :
- Sans soins, une créature meurt en **environ 30 à 40 tours** (la faim dépasse 80 vers le tour 12, puis la santé chute).
- Une partie bien menée jusqu'au stade Ancien dure **plus de 400 tours**.
- Taille du fichier de sauvegarde : **moins de 1 Ko**.

---

## 6. Sorties du programme

- Affichage à chaque tour : nom, stade, âge, les 5 statistiques sous forme de barres (`[#######---] 70`), l'état (endormie ou malade) et une petite représentation ASCII de la créature selon son humeur.
- Messages d'alerte quand une statistique devient critique (ex. : « Moumou a très faim ! »).
- Écran de fin si la créature meurt (âge atteint, cause principale).

---

## 7. Fonctionnalités

### 7.1 Version élémentaire (rendu intermédiaire – 14/12)
- Créer une créature avec un nom
- Les 5 statistiques et leur évolution par tour
- Les actions Nourrir, Jouer, Laver, Dormir
- L'affichage des stats
- La mort de la créature

### 7.2 Version finale (27/01)
- Stades de vie
- Maladie et soins
- Sauvegarde et chargement (JSON)
- Dessins ASCII selon l'humeur
- Alertes et écran de fin

### 7.3 Bonus (si le temps le permet)
- Plusieurs espèces avec des statistiques différentes
- Mini-jeu (pierre-feuille-ciseaux) dans l'action Jouer
- Prise en compte du temps réel écoulé entre deux sessions

Choix justifié par la faisabilité : les fonctionnalités de la version élémentaire forment le cœur du jeu et sont réalisables en premier. Les bonus sont indépendants et peuvent être abandonnés sans casser le reste.

---

## 8. Structure prévue du code

```
pet-life/
├── main.py        # point d'entrée, boucle de jeu
├── pet.py         # classe Pet : stats, évolution, actions
├── display.py     # affichage console (barres, ASCII)
├── save.py        # sauvegarde / chargement JSON
├── tests/
│   └── test_pet.py  # tests de validation
├── SPECS.md
└── README.md
```

---

## 9. Plan de tests (aperçu)

| Test | Entrée | Résultat attendu |
|---|---|---|
| Bornage | Nourrir avec Faim = 10 | Faim = 0 (pas −20) |
| Saisie invalide | « abc » dans le menu | message d'erreur, l'âge ne change pas |
| Endormie | Nourrir pendant le sommeil | action refusée |
| Mort | 40 tours sans action | Santé = 0, fin de partie |
| Sauvegarde | sauvegarder puis recharger | stats identiques |
| Fichier corrompu | `save.json` invalide | nouvelle partie sans crash |
