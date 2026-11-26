# -*- coding: utf-8 -*-
"""
display.py - Tout l'affichage console du jeu.

Ce fichier ne contient aucune regle de jeu : il se contente de dessiner
l'ecran a partir d'un objet Bytou. Les dessins sont volontairement en ASCII
pur (pas d'accent, pas de caractere special) pour ne jamais casser
l'affichage dans PowerShell sous Windows.
"""

import os

# ---------------------------------------------------------------------------
# Couleurs ANSI
# ---------------------------------------------------------------------------
# Un code ANSI est une petite sequence que le terminal interprete comme
# "change de couleur". RESET remet la couleur normale.
VERT = "\033[32m"
ORANGE = "\033[33m"
ROUGE = "\033[31m"
CYAN = "\033[36m"
GRIS = "\033[90m"
RESET = "\033[0m"


def activer_couleurs():
    """Active les couleurs ANSI dans la console Windows.

    Sous Windows 10 et 11, un simple os.system("") suffit : cela ouvre une
    sous-console et active au passage le mode ANSI du terminal courant.
    Sous Linux et macOS, les couleurs marchent deja, l'appel est inoffensif.
    """
    if os.name == "nt":
        os.system("")


def effacer_ecran():
    """Efface l'ecran pour donner l'impression d'une fenetre fixe."""
    if os.name == "nt":
        os.system("cls")
    else:
        os.system("clear")


# ---------------------------------------------------------------------------
# Dessins ASCII de Bytou
# ---------------------------------------------------------------------------
# Pour chaque humeur, on connait les yeux (3 caracteres) et la bouche
# (4 caracteres). On les glisse ensuite dans le dessin du stade en
# remplacant les marques "YYY" et "MMMM". Toutes les variantes gardent donc
# exactement la meme largeur, et les cadres restent bien alignes.
VISAGES = {
    "content": {"yeux": "o o", "bouche": "\\__/"},
    "triste": {"yeux": "u u", "bouche": "/--\\"},
    "affame": {"yeux": "@ @", "bouche": "<~~>"},
    "veille": {"yeux": "- -", "bouche": "...."},
    "bugue": {"yeux": "x x", "bouche": "#--#"},
}

# Stade Bit : Bytou n'est encore qu'un seul bit, un seul "0" qui clignote.
# Ce stade n'a pas de visage, on ecrit donc ses 5 variantes a la main.
DESSINS_BIT = {
    "content": [
        "    _    ",
        "   (0)   ",
        "    *    ",
    ],
    "triste": [
        "    _    ",
        "   (o)   ",
        "    .    ",
    ],
    "affame": [
        "    _    ",
        "   (0)   ",
        "   ...   ",
    ],
    "veille": [
        "    _    ",
        "   (-)   ",
        "   zzz   ",
    ],
    "bugue": [
        "    _    ",
        "   (x)   ",
        "   !!!   ",
    ],
}

# Stade Octet : un petit bloc de 8 bits, avec un visage.
MODELE_OCTET = [
    ".--------.",
    "|  YYY   |",
    "|  MMMM  |",
    "'--------'",
]

# Stade Script : il a maintenant de petites pattes en accolades { }.
MODELE_SCRIPT = [
    " .--------.",
    "{|  YYY   |}",
    " |  MMMM  |",
    " '--------'",
    "   /    \\",
]

# Stade Programme : il porte des lunettes de hacker [ ].
MODELE_PROGRAMME = [
    " .----------.",
    "{| [YYY]    |}",
    " |   MMMM   |",
    " '----------'",
    "   /      \\",
]

# Stade Legacy : vieux programme, couvert de poussiere (les ~).
MODELE_LEGACY = [
    " .----------.",
    "{| [YYY]    |}",
    " |   MMMM   |",
    " |  ~~~~~~  |",
    " '----------'",
    "   /      \\",
]

MODELES_PAR_STADE = {
    "Octet": MODELE_OCTET,
    "Script": MODELE_SCRIPT,
    "Programme": MODELE_PROGRAMME,
    "Legacy": MODELE_LEGACY,
}


def dessin(stade, humeur):
    """Renvoie la liste des lignes du dessin pour un stade et une humeur."""
    # Securite : si l'humeur est inconnue, on prend "content".
    if humeur not in VISAGES:
        humeur = "content"

    if stade == "Bit":
        return DESSINS_BIT[humeur]

    modele = MODELES_PAR_STADE.get(stade, MODELE_OCTET)
    yeux = VISAGES[humeur]["yeux"]
    bouche = VISAGES[humeur]["bouche"]

    lignes = []
    for ligne in modele:
        lignes.append(ligne.replace("YYY", yeux).replace("MMMM", bouche))
    return lignes


# ---------------------------------------------------------------------------
# Barres de statistiques
# ---------------------------------------------------------------------------

LARGEUR_BARRE = 10


def couleur_de(valeur, inverse=False):
    """Choisit la couleur d'une barre.

    inverse=True pour les stats ou une valeur HAUTE est mauvaise
    (c'est le cas des Donnees : 100 = affame).
    """
    if inverse:
        valeur = 100 - valeur
    if valeur >= 60:
        return VERT
    if valeur >= 30:
        return ORANGE
    return ROUGE


def barre(valeur, inverse=False):
    """Construit une barre coloree du style [#######---]  70."""
    remplis = valeur * LARGEUR_BARRE // 100
    vides = LARGEUR_BARRE - remplis
    couleur = couleur_de(valeur, inverse)
    dessin_barre = "[" + "#" * remplis + "-" * vides + "]"
    # On remet la couleur normale juste apres, sinon tout le reste serait colore.
    return couleur + dessin_barre + RESET + " " + str(valeur).rjust(3)


def ligne_stat(nom, valeur, inverse=False):
    """Une ligne complete : le nom de la stat aligne, puis sa barre."""
    return "  " + nom.ljust(10) + " " + barre(valeur, inverse)


# ---------------------------------------------------------------------------
# Ecrans
# ---------------------------------------------------------------------------

LARGEUR_CADRE = 46


def _cadre_haut(titre):
    return "+" + ("-" * (LARGEUR_CADRE - 2)) + "+" + "\n" \
        + "|" + titre.center(LARGEUR_CADRE - 2) + "|" + "\n" \
        + "+" + ("-" * (LARGEUR_CADRE - 2)) + "+"


def afficher_ecran(bytou, messages):
    """Dessine l'ecran complet d'un tour de jeu."""
    effacer_ecran()
    print(CYAN + _cadre_haut("BYTOU - votre virus de compagnie") + RESET)
    print()

    # Etat general en une ligne.
    etats = []
    if bytou.endormi:
        etats.append("EN VEILLE")
    if bytou.bug:
        etats.append("BUGUE")
    if not etats:
        etats.append("actif")
    print("  " + bytou.nom + "   stade : " + bytou.stade()
          + "   age : " + str(bytou.age) + " tours")
    print("  etat : " + ", ".join(etats))
    print()

    # Le dessin.
    for ligne in dessin(bytou.stade(), bytou.humeur_affichee()):
        print("      " + ligne)
    print()

    # Les 5 statistiques.
    print(ligne_stat("Donnees", bytou.donnees, inverse=True))
    print(ligne_stat("Batterie", bytou.batterie))
    print(ligne_stat("Humeur", bytou.humeur))
    print(ligne_stat("Memoire", bytou.memoire))
    print(ligne_stat("Integrite", bytou.integrite))
    if bytou.integrite_max() < 100:
        print(GRIS + "  (stade Legacy : integrite plafonnee a "
              + str(bytou.integrite_max()) + ")" + RESET)
    print()

    # Les messages du tour precedent.
    if messages:
        for message in messages:
            print(ORANGE + "  > " + message + RESET)
        print()


MENU = [
    "1. Nourrir (donner un fichier)",
    "2. Jouer (deviner le mot de passe)",
    "3. Nettoyer le cache",
    "4. Mode veille / reveil",
    "5. Lancer l'antivirus",
    "6. Ne rien faire",
    "7. Sauvegarder et quitter",
]


def afficher_menu():
    """Affiche le menu numerote des actions."""
    print("  Que veux-tu faire ?")
    for ligne in MENU:
        print("    " + ligne)
    print()


def afficher_erreur(message):
    """Affiche une erreur de saisie en rouge, sans faire passer de tour."""
    print(ROUGE + "  [!] " + message + RESET)


def ecran_de_fin(bytou):
    """Affiche l'ecran de mort de Bytou."""
    effacer_ecran()
    print(ROUGE + _cadre_haut("Bytou.exe a cesse de fonctionner") + RESET)
    print()
    for ligne in dessin(bytou.stade(), "bugue"):
        print("      " + ligne)
    print()
    print("  " + bytou.nom + " a ete supprime.")
    print("  Stade atteint      : " + bytou.stade())
    print("  Age atteint        : " + str(bytou.age) + " tours")
    print("  Cause principale   : " + bytou.cause_principale())
    print()
    print(GRIS + "  Merci d'avoir joue." + RESET)
    print()
