# Bytou – Spécifications fonctionnelles

Projet SAE S1 – EPITA
Langage : Python 3 (**mode console uniquement**, aucune bibliothèque externe)

---

## 1. Présentation

**Bytou** est un jeu de simulation en console inspiré des Tamagotchis, sur le thème
de la cybersécurité. Le joueur adopte un petit virus informatique apprivoisé et
doit s'en occuper : lui donner des fichiers à avaler, jouer avec lui, vider son
cache, le mettre en veille pour recharger sa batterie et lancer l'antivirus quand
il attrape un bug.

Si Bytou est négligé, son **intégrité** baisse. À 0, il est supprimé : la partie
est perdue et l'écran affiche « Bytou.exe a cessé de fonctionner ».

Le vocabulaire du jeu reprend celui de l'informatique : chaque statistique est la
version « cyber » d'un besoin classique de Tamagotchi.

| Besoin classique | Dans Bytou |
|---|---|
| Faim | Données |
| Énergie | Batterie |
| Humeur | Humeur |
| Propreté | Mémoire (fichiers temporaires) |
| Santé | Intégrité |
| Maladie | Bug |
| Soigner | Lancer l'antivirus |
| Laver | Nettoyer le cache |
| Dormir | Mode veille |

---

## 2. Paramètres d'entrée

### 2.1 Saisies du joueur

| Paramètre | Type | Valeurs possibles | Cas particuliers |
|---|---|---|---|
| Nom de Bytou | texte | 1 à 15 caractères, espaces de début/fin retirés | vide ou espaces seuls → redemandé ; plus de 15 caractères → redemandé |
| Choix d'action (menu) | entier | 1 à 7 | lettre, nombre hors menu, saisie vide, nombre à virgule → message d'erreur, **aucun tour ne passe** |
| Choix du fichier à donner | entier | 1 à 4 | toute autre saisie → action annulée, **aucun tour ne passe** |
| Essai du mini-jeu | texte | mot de 4 lettres de l'alphabet | mauvaise longueur, chiffre, espace → refusé, **l'essai n'est pas décompté** |

Toute saisie invalide est donc refusée proprement : le programme affiche un
message, ne plante jamais, et le temps du jeu n'avance pas.

### 2.2 Statistiques de Bytou

Les 5 statistiques sont des **entiers bornés entre 0 et 100**.

| Statistique | Départ | Signification | 0 = | 100 = |
|---|---|---|---|---|
| Données | 20 | besoin de données à avaler (la faim) | rassasié | affamé |
| Batterie | 80 | énergie disponible | à plat | chargée |
| Humeur | 70 | moral | déprimé | ravi |
| Mémoire | 80 | mémoire libre (se remplit de fichiers temporaires) | saturée | libre |
| Intégrité | 100 | état général du programme | **supprimé** | parfaite |

Attention au sens de lecture : **Données** est la seule statistique où une valeur
haute est mauvaise. C'est pour cela que sa barre est colorée à l'envers des autres.

Autres paramètres :

| Paramètre | Type | Valeurs |
|---|---|---|
| Âge | entier (en tours) | 0 → ∞ |
| Stade d'évolution | dérivé de l'âge | Bit, Octet, Script, Programme, Legacy |
| En veille | booléen | vrai / faux |
| Bug | booléen | vrai / faux |
| Dégâts par cause | 4 compteurs entiers | sert uniquement à afficher la cause de la mort |

### 2.3 Fichier de sauvegarde

| Paramètre | Format | Cas particuliers |
|---|---|---|
| `save.json` | JSON, écrit à la demande du joueur (action 7) | **absent** → nouvelle partie, sans message d'erreur ; **corrompu / illisible** → message puis nouvelle partie, sans plantage ; **JSON valide mais pas un dictionnaire** (`42`, `[]`) → message puis nouvelle partie ; **valeurs hors bornes** → ramenées entre 0 et 100 ; **champ manquant ou du mauvais type** → valeur par défaut ; **nom vide** → « Bytou » ; **âge négatif** → 0 ; booléen autre que `true` → `false` |

Le fichier est supprimé quand Bytou meurt : une partie perdue ne doit pas pouvoir
être rechargée.

---

## 3. Le temps

Le jeu fonctionne **au tour par tour** : **une action acceptée du joueur = 1 tour**.
Une action refusée (Bytou en veille, saisie invalide) ne fait pas passer de tour.

*Choix justifié par la faisabilité* : un temps réel continu demanderait un
affichage non bloquant ou du multithreading, ce qui est complexe en console et peu
testable. Le tour par tour est simple, déterministe, et il suffit d'appeler
`passer_tour()` dans un test pour simuler des centaines d'heures de jeu.

---

## 4. Relations entre paramètres

### 4.1 Évolution automatique à chaque tour (relations linéaires)

| Statistique | Bytou éveillé | Bytou en veille |
|---|---|---|
| Données | +5 | +2 |
| Batterie | −4 | +10 |
| Humeur | −3 | 0 |
| Mémoire | −3 | −1 |

Le mode veille est donc le seul moyen de recharger la batterie, mais le temps
continue de passer : Bytou vieillit et a faim pendant son sommeil.

### 4.2 Effet des actions du joueur

| Action | Effets | Conditions de refus |
|---|---|---|
| 1. Nourrir | dépend du fichier (§ 4.3) | en veille ; fichier inconnu |
| 2. Jouer | Humeur +20 si le mot de passe est trouvé, +5 sinon ; Batterie −15 ; Données +10 | en veille ; Batterie < 15 |
| 3. Nettoyer le cache | Mémoire = 100 ; Humeur −5 | en veille |
| 4. Veille / réveil | inverse l'état de veille | jamais refusée |
| 5. Lancer l'antivirus | si bug : bug = faux, Humeur −10 ; sinon : Humeur −2 | en veille |
| 6. Ne rien faire | fait juste passer un tour | jamais refusée |
| 7. Sauvegarder et quitter | écrit `save.json` et arrête le jeu | jamais refusée |

Cas particulier : si Données = 0, Bytou est rassasié et **refuse** le fichier.
L'action est quand même acceptée (le tour passe) mais Humeur −5 : il n'aime pas
qu'on le gave.

L'antivirus lancé pour rien coûte un peu d'humeur (−2) : cela évite de pouvoir
l'enchaîner gratuitement et pousse le joueur à surveiller l'état affiché.

### 4.3 Les quatre types de fichiers

| Fichier | Données | Mémoire | Humeur | Risque de bug | Idée |
|---|---|---|---|---|---|
| `.txt` | −15 | −2 | 0 | 0 % | léger, très sain, mais nourrit peu |
| `.jpg` | −25 | −8 | +3 | 0 % | nourrissant, prend de la place |
| `.mp3` | −20 | −6 | +10 | 0 % | le préféré de Bytou : il remonte l'humeur |
| `.exe` | −45 | −15 | +5 | **40 %** | le plus nourrissant, mais peut contenir un virus |

Mémoire est **négative** partout : stocker un fichier remplit la mémoire.
C'est ce qui relie l'action Nourrir à l'action Nettoyer le cache.

*Choix justifié* : ces 4 valeurs créent un vrai dilemme. Le `.exe` est tentant
quand Données est très haut, mais 40 % de risque de bug correspond à −8 d'intégrité
par tour jusqu'au prochain antivirus. Donner 3 `.txt` coûte 3 tours (donc +15 de
Données au passage) : aucun fichier n'est le meilleur dans toutes les situations.

### 4.4 Relations conditionnelles sur l'intégrité (relations à seuils)

Dans cet ordre, à chaque tour, les effets se **cumulent** :

| Condition | Effet |
|---|---|
| Mémoire < 20 et pas déjà bugué | 20 % de chance d'attraper un bug |
| Données > 80 | Intégrité −5 |
| Bug | Intégrité −8 |
| Batterie = 0 | veille forcée **et** Intégrité −5 |
| Humeur < 20 | Intégrité −2 |
| Batterie = 100 pendant la veille | réveil automatique |
| Données < 50 **et** Batterie > 30 **et** Humeur > 50 **et** Mémoire > 50 **et** pas de bug | Intégrité +3 |

Le pire cas cumulé est donc −20 d'intégrité en un seul tour (faim + bug + batterie
vide + déprime), soit une mort en 5 tours depuis 100.

La maladie a deux sources, comme demandé : la mémoire saturée (< 20) et le `.exe`.

### 4.5 Invariants

Ces propriétés sont vraies à tout moment de l'exécution et sont vérifiées par les
tests :

1. Chacune des 5 statistiques est un entier compris entre 0 et 100 (la fonction
   `pet.borner` est appelée après chaque modification).
2. L'intégrité ne dépasse jamais `integrite_max()`, soit 100, ou **70 au stade Legacy**.
3. L'âge ne fait que croître et n'est jamais négatif.
4. Intégrité = 0 ⇔ Bytou est mort : la partie s'arrête, plus aucune action n'est possible.
5. Un Bytou en veille ne peut ni être nourri, ni jouer, ni être nettoyé, ni être
   soigné : ces actions ne modifient **aucune** statistique et ne font pas passer de tour.
6. Une action refusée laisse l'état du jeu strictement identique.
7. Le stade d'évolution est entièrement déterminé par l'âge.
8. Toutes les variantes de dessin d'un même stade ont exactement la même largeur,
   donc les cadres ASCII restent alignés.

---

## 5. Stades d'évolution et ordres de grandeur

### 5.1 Les cinq stades

| Stade | Âge (tours) | Apparence | Particularité de jeu |
|---|---|---|---|
| **Bit** | 0 – 4 | un simple `0` qui clignote | aucune |
| **Octet** | 5 – 49 | un bloc avec un visage | Données montent 1,5× plus vite (+8 au lieu de +5) |
| **Script** | 50 – 149 | petites pattes en accolades `{ }` | aucune |
| **Programme** | 150 – 399 | lunettes de hacker `[ ]` | Batterie baisse 1,5× moins vite (−3 au lieu de −4) |
| **Legacy** | 400 + | vieux programme couvert de poussière `~~~` | **Intégrité plafonnée à 70** |

Chaque stade a son propre dessin ASCII, avec **5 variantes** selon l'état :
content, triste, affamé (Données ≥ 70), en veille, bugué. Le bug est prioritaire
sur la veille, qui est prioritaire sur la faim, qui est prioritaire sur la tristesse.

*Choix justifié par la faisabilité* : plutôt que d'écrire 25 dessins à la main,
chaque stade (sauf Bit) est un **modèle** contenant les marques `YYY` (3 caractères
d'yeux) et `MMMM` (4 caractères de bouche), remplacées selon l'humeur. Il n'y a
donc que 4 modèles et 5 visages à maintenir, et l'alignement est garanti par
construction.

### 5.2 Ordres de grandeur (valeurs mesurées sur le code)

| Situation | Résultat |
|---|---|
| Joueur qui ne fait **rien** (action 6 en boucle) | Données dépasse 80 au tour 10, batterie à 0 vers le tour 20, **mort entre le tour 23 et le tour 25** (mesuré sur 300 parties) |
| Joueur qui nourrit, nettoie et gère la veille mais **ne joue jamais** | survit jusque vers le **tour 250**, puis meurt d'humeur basse (−2 par tour) |
| Joueur attentif (nourrit, nettoie, met en veille **et** joue) | survit indéfiniment, atteint le stade Legacy au tour 400 |
| Pire cas théorique | 5 tours pour passer de 100 à 0 d'intégrité |
| Taille du fichier `save.json` | moins de 1 Ko |

Ces chiffres montrent que les trois actions de soin (nourrir, nettoyer, veille)
ne suffisent pas : le mini-jeu est **nécessaire** à la survie à long terme, ce qui
l'empêche d'être un simple bonus décoratif.

---

## 6. Le mini-jeu « deviner le mot de passe »

| Paramètre | Valeur |
|---|---|
| Mots possibles | 10 mots de 4 lettres sur le thème informatique (`code`, `byte`, `ping`, `root`, `hack`, `data`, `loop`, `bash`, `hash`, `node`) |
| Longueur du mot | 4 lettres |
| Nombre d'essais | 3 |
| Indice après chaque essai | nombre de **lettres bien placées** |
| Saisie invalide | message d'erreur, l'essai **n'est pas** décompté |
| Récompense | Humeur +20 si trouvé, +5 sinon |

La probabilité de trouver au hasard est faible (1 chance sur 10 par essai au
mieux), mais l'indice « lettres bien placées » rend le jeu gagnable en 3 essais
avec un peu de logique. Et même en cas d'échec, Bytou gagne +5 d'humeur : jouer
n'est jamais une mauvaise idée, seule la batterie limite l'abus.

---

## 7. Sorties du programme

### 7.1 Écran de jeu, redessiné à chaque tour

L'écran est **effacé** au début de chaque tour (`cls` sous Windows, `clear`
ailleurs) pour donner l'illusion d'une fenêtre fixe. Il contient :

1. un cadre de titre ;
2. le nom, le stade et l'âge en tours ;
3. l'état (`actif`, `EN VEILLE`, `BUGUE`) ;
4. le dessin ASCII du stade, dans la variante correspondant à l'état ;
5. les 5 statistiques sous forme de barres de 10 caractères : `[#######---]  70` ;
6. les messages du tour (alertes, effets de l'action) ;
7. le menu numéroté des 7 actions.

**Couleurs ANSI** : vert si la valeur est ≥ 60, orange si ≥ 30, rouge en dessous.
Pour Données, la couleur est calculée sur `100 − valeur`, car une valeur haute y
est mauvaise. Le mode ANSI de la console Windows est activé au lancement par un
`os.system("")`, ce qui suffit sous Windows 10 et 11.

**Contrainte d'encodage** : les dessins et les barres n'utilisent **que de l'ASCII**
(`# - [ ] { } / \ ~ . ' | + o u @ x`). Aucun accent, aucun caractère Unicode qui
pourrait s'afficher de travers dans PowerShell. Un test vérifie automatiquement
que chaque ligne de chaque dessin est bien de l'ASCII pur.

### 7.2 Écran de fin

Quand l'intégrité atteint 0 : écran rouge « Bytou.exe a cessé de fonctionner »,
avec le dessin bugué du stade atteint, le stade, **l'âge atteint** et la
**cause principale** de la mort.

La cause principale est déterminée par 4 compteurs mis à jour à chaque dégât
(faim, bug, batterie, humeur) : on affiche celui qui a retiré le plus d'intégrité.

---

## 8. Fonctionnalités

### 8.1 Version élémentaire (rendu intermédiaire)
- Créer Bytou avec un nom
- Les 5 statistiques et leur évolution par tour
- Les actions Nourrir, Jouer, Nettoyer, Veille
- L'affichage des statistiques
- La mort de Bytou

### 8.2 Version finale
- Les 4 types de fichiers avec des effets différents
- Le mini-jeu de mot de passe
- Le bug et l'antivirus
- Les 5 stades d'évolution avec dessins ASCII et variantes d'humeur
- Sauvegarde et chargement JSON robustes
- Effacement de l'écran, couleurs ANSI, écran de fin

### 8.3 Bonus (si le temps le permet)
- Plusieurs espèces de virus avec des statistiques de départ différentes
- D'autres mini-jeux dans l'action Jouer
- Prise en compte du temps réel écoulé entre deux sessions

*Choix justifié par la faisabilité* : les bonus sont indépendants et peuvent être
abandonnés sans rien casser. À l'inverse, la séparation règles / affichage /
sauvegarde (§ 9) a été faite dès le début, car la reprendre ensuite aurait coûté
beaucoup plus cher.

---

## 9. Structure du code

```
projet-sae/
├── main.py            # point d'entree, boucle de jeu, lecture des saisies
├── pet.py             # classe Bytou : stats, bornage, actions, tours, stades
├── display.py         # affichage console : ecran, barres ANSI, dessins ASCII
├── save.py            # sauvegarde / chargement JSON + validation
├── minigame.py        # mini-jeu "deviner le mot de passe"
├── tests/
│   └── test_pet.py    # tests de validation (unittest)
├── SPECS.md
└── README.md
```

Le découpage suit une règle simple : **`pet.py` ne contient aucun `print` ni aucun
`input`**. Toutes les règles du jeu sont donc testables sans écran ni clavier, ce
qui explique qu'un seul fichier de test puisse couvrir presque tout le jeu.

Chaque action de `pet.py` renvoie un couple `(accepté, message)` :
`accepté = False` signifie que `main.py` ne doit **pas** appeler `passer_tour()`.
C'est ce mécanisme qui garantit qu'une action refusée ne fait pas avancer le temps.

---

## 10. Plan de tests

Les tests sont écrits avec le module standard `unittest`.

| Famille | Ce qui est vérifié |
|---|---|
| Bornage | `borner()` aux extrêmes ; nourrir avec Données = 10 donne 0 et non −5 ; nettoyer depuis 95 donne 100 ; après 50 tours, aucune statistique hors de [0, 100] |
| Veille | les 4 actions refusées en veille ; une action refusée ne modifie **rien** ; bascule veille/réveil ; réveil automatique à Batterie 100 ; veille forcée à Batterie 0 |
| Fichiers | effet exact de `.txt`, `.jpg`, `.mp3`, `.exe` ; `.exe` donne un bug quand le hasard est forcé ; extension inconnue refusée ; refus de manger si Données = 0 |
| Bug | mémoire < 20 donne un bug ; mémoire pleine n'en donne pas ; le bug coûte 8 d'intégrité par tour ; l'antivirus soigne et coûte 10 d'humeur ; antivirus à vide coûte 2 |
| Stades | les 10 bornes d'âge ; plafond d'intégrité à 70 au stade Legacy ; Octet a plus faim ; Programme économise sa batterie |
| Mort | Intégrité 0 = mort ; mort par bug avec la bonne cause principale ; mort par négligence en moins de 120 tours ; cause inconnue si aucun dégât |
| Sauvegarde | aller-retour identique ; fichier absent sans message ; fichier corrompu ; JSON valide mais mauvais format ; valeurs hors bornes ramenées ; champs manquants ou mal typés ; plafond Legacy appliqué au chargement ; suppression idempotente |
| Mini-jeu | comptage des lettres bien placées ; validation de la saisie ; victoire ; défaite après 3 essais ; **une saisie invalide ne consomme pas d'essai** ; tous les mots font bien 4 lettres |
| Saisies du menu | choix valides acceptés ; `""`, `abc`, `0`, `8`, `-1`, `3.5` refusés ; sous-menu de fichier idem |
| Affichage | barres aux extrêmes ; couleur inversée pour Données ; un dessin pour chaque stade × chaque humeur, sans marque `YYY`/`MMMM` oubliée ; dessins en **ASCII pur** ; largeur constante entre variantes |

Le hasard est neutralisé dans les tests en remplaçant temporairement
`pet.random.random` par une fonction qui renvoie une valeur fixe. Les tests de
sauvegarde travaillent dans un dossier temporaire, jamais sur le vrai `save.json`.

Résultat actuel : **55 tests, tous au vert**.
