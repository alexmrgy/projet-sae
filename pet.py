# -*- coding: utf-8 -*-
"""
pet.py - La creature du jeu : "Bytou", un petit virus informatique apprivoise.

Ce fichier contient UNIQUEMENT les regles du jeu (les calculs sur les stats).
Il n'affiche jamais rien et ne lit jamais le clavier : c'est volontaire, cela
permet de tester toutes les regles sans avoir besoin d'un ecran ni d'un joueur.
"""

import random

# ---------------------------------------------------------------------------
# Constantes du jeu
# ---------------------------------------------------------------------------

# Toutes les statistiques sont des entiers bornes entre ces deux valeurs.
MIN_STAT = 0
MAX_STAT = 100

# Effets de chaque type de fichier que le joueur peut donner a Bytou.
# "donnees" est NEGATIF car nourrir Bytou fait BAISSER sa faim (ses donnees).
# "memoire" est NEGATIF car stocker un fichier remplit la memoire.
# "risque_bug" est une probabilite entre 0.0 (jamais) et 1.0 (toujours).
NOURRITURES = {
    ".txt": {"donnees": -15, "memoire": -2, "humeur": 0, "risque_bug": 0.0},
    ".jpg": {"donnees": -25, "memoire": -8, "humeur": 3, "risque_bug": 0.0},
    ".mp3": {"donnees": -20, "memoire": -6, "humeur": 10, "risque_bug": 0.0},
    ".exe": {"donnees": -45, "memoire": -15, "humeur": 5, "risque_bug": 0.4},
}

# Stades d'evolution, du plus vieux au plus jeune.
# On lit cette liste de haut en bas et on garde le premier stade dont l'age
# minimum est atteint : c'est plus simple qu'une longue suite de if/elif.
STADES = [
    (400, "Legacy"),
    (150, "Programme"),
    (50, "Script"),
    (5, "Octet"),
    (0, "Bit"),
]

# Au stade Legacy, Bytou est vieux : son integrite ne peut plus remonter a 100.
INTEGRITE_MAX_LEGACY = 70

# Batterie minimum pour pouvoir jouer.
BATTERIE_MIN_POUR_JOUER = 15

# Probabilite d'attraper un bug quand la memoire est saturee.
RISQUE_BUG_MEMOIRE = 0.2
SEUIL_MEMOIRE_CRITIQUE = 20


def borner(valeur, minimum=MIN_STAT, maximum=MAX_STAT):
    """Ramene une valeur entre minimum et maximum.

    C'est la fonction qui garantit l'invariant "toute stat reste entre 0 et 100".
    Exemple : borner(-10) vaut 0, borner(130) vaut 100.
    """
    if valeur < minimum:
        return minimum
    if valeur > maximum:
        return maximum
    return valeur


class Bytou:
    """La creature. Elle connait ses stats et sait les faire evoluer."""

    def __init__(self, nom="Bytou"):
        self.nom = nom

        # Les 5 statistiques du sujet.
        self.donnees = 20     # 0 = rassasie, 100 = affame
        self.batterie = 80    # 0 = a plat,   100 = chargee
        self.humeur = 70      # 0 = deprime,  100 = ravi
        self.memoire = 80     # 0 = saturee,  100 = libre
        self.integrite = 100  # 0 = Bytou est supprime

        self.age = 0          # en nombre de tours
        self.endormi = False  # vrai = mode veille
        self.bug = False      # vrai = Bytou a attrape un bug (la "maladie")

        # On compte les degats infliges a l'integrite par chaque cause.
        # Cela sert uniquement a afficher la "cause principale" a l'ecran de fin.
        self.degats = {"donnees": 0, "bug": 0, "batterie": 0, "humeur": 0}

    # -----------------------------------------------------------------
    # Informations calculees a partir des stats
    # -----------------------------------------------------------------

    def stade(self):
        """Renvoie le nom du stade d'evolution correspondant a l'age actuel."""
        for age_minimum, nom_du_stade in STADES:
            if self.age >= age_minimum:
                return nom_du_stade
        return "Bit"  # securite, normalement jamais atteint

    def integrite_max(self):
        """Integrite maximum autorisee (reduite au stade Legacy)."""
        if self.stade() == "Legacy":
            return INTEGRITE_MAX_LEGACY
        return MAX_STAT

    def est_mort(self):
        """Vrai si Bytou a ete supprime."""
        return self.integrite <= MIN_STAT

    def humeur_affichee(self):
        """Renvoie un mot cle decrivant l'etat de Bytou, pour choisir le dessin.

        L'ordre des tests donne la priorite : un bug se voit avant la faim, etc.
        """
        if self.bug:
            return "bugue"
        if self.endormi:
            return "veille"
        if self.donnees >= 70:
            return "affame"
        if self.humeur < 40:
            return "triste"
        return "content"

    def cause_principale(self):
        """Renvoie en francais la cause qui a fait le plus de degats."""
        libelles = {
            "donnees": "la faim (trop de donnees reclamees)",
            "bug": "un bug non soigne",
            "batterie": "une batterie vide",
            "humeur": "une humeur trop basse",
        }
        # max() avec key= renvoie la cle dont la valeur associee est la plus grande.
        cause = max(self.degats, key=lambda cle: self.degats[cle])
        if self.degats[cause] == 0:
            return "une cause inconnue"
        return libelles[cause]

    # -----------------------------------------------------------------
    # Bornage
    # -----------------------------------------------------------------

    def borner_toutes(self):
        """Remet toutes les stats dans leurs bornes. Appelee apres chaque modif."""
        self.donnees = borner(self.donnees)
        self.batterie = borner(self.batterie)
        self.humeur = borner(self.humeur)
        self.memoire = borner(self.memoire)
        self.integrite = borner(self.integrite, MIN_STAT, self.integrite_max())
        if self.age < 0:
            self.age = 0

    def _blesser(self, degats, cause):
        """Fait baisser l'integrite et retient la cause (pour l'ecran de fin)."""
        self.integrite -= degats
        self.degats[cause] += degats

    # -----------------------------------------------------------------
    # Actions du joueur
    #
    # Chaque action renvoie un couple (accepte, message) :
    #   - accepte = False -> l'action est refusee, AUCUN tour ne passe
    #   - accepte = True  -> l'action a eu lieu, le tour passera
    # -----------------------------------------------------------------

    def nourrir(self, extension):
        """Donne un fichier a Bytou."""
        if self.endormi:
            return False, "Bytou est en veille : impossible de le nourrir."
        if extension not in NOURRITURES:
            return False, "Type de fichier inconnu."

        if self.donnees <= MIN_STAT:
            # Deja rassasie : il refuse, et cela ne lui fait pas plaisir.
            self.humeur -= 5
            self.borner_toutes()
            return True, "Bytou est rassasie, il refuse le fichier."

        effets = NOURRITURES[extension]
        self.donnees += effets["donnees"]
        self.memoire += effets["memoire"]
        self.humeur += effets["humeur"]
        self.borner_toutes()

        message = "Bytou avale le fichier " + extension + "."
        # Un .exe peut contenir du code malveillant : risque de bug.
        if not self.bug and random.random() < effets["risque_bug"]:
            self.bug = True
            message = message + " Attention, ce fichier contenait un BUG !"
        return True, message

    def peut_jouer(self):
        """Dit si l'action Jouer est possible (teste avant de lancer le mini-jeu)."""
        if self.endormi:
            return False, "Bytou est en veille : impossible de jouer."
        if self.batterie < BATTERIE_MIN_POUR_JOUER:
            return False, ("Batterie trop faible pour jouer (il en faut "
                           + str(BATTERIE_MIN_POUR_JOUER) + " au minimum).")
        return True, ""

    def jouer(self, reussi):
        """Applique les effets d'une partie de mini-jeu.

        reussi = True si le joueur a devine le mot de passe.
        """
        accepte, message = self.peut_jouer()
        if not accepte:
            return False, message

        if reussi:
            self.humeur += 20
            message = "Bytou est fier de toi : mot de passe trouve !"
        else:
            self.humeur += 5
            message = "Mot de passe non trouve, mais Bytou s'est amuse."
        self.batterie -= 15
        self.donnees += 10
        self.borner_toutes()
        return True, message

    def nettoyer_cache(self):
        """Vide les fichiers temporaires : la memoire repasse au maximum."""
        if self.endormi:
            return False, "Bytou est en veille : impossible de nettoyer le cache."
        self.memoire = MAX_STAT
        self.humeur -= 5
        self.borner_toutes()
        return True, "Cache vide : la memoire de Bytou est de nouveau libre."

    def basculer_veille(self):
        """Met Bytou en veille, ou le reveille."""
        self.endormi = not self.endormi
        if self.endormi:
            return True, "Bytou passe en mode veille."
        return True, "Bytou se reveille."

    def lancer_antivirus(self):
        """Soigne le bug s'il y en a un."""
        if self.endormi:
            return False, "Bytou est en veille : impossible de lancer l'antivirus."
        if self.bug:
            self.bug = False
            self.humeur -= 10
            self.borner_toutes()
            return True, "L'antivirus a supprime le bug. Bytou n'a pas aime."
        self.humeur -= 2
        self.borner_toutes()
        return True, "Analyse terminee : aucun bug detecte."

    def ne_rien_faire(self):
        """Laisse simplement passer un tour."""
        return True, "Tu regardes Bytou clignoter."

    # -----------------------------------------------------------------
    # Passage du temps : 1 action du joueur = 1 tour
    # -----------------------------------------------------------------

    def passer_tour(self):
        """Avance le jeu d'un tour. Renvoie la liste des messages a afficher."""
        messages = []
        self.age += 1

        # --- 1) Evolution automatique des stats -----------------------
        stade = self.stade()
        if self.endormi:
            # En veille, Bytou recharge sa batterie et consomme peu.
            self.donnees += 2
            self.batterie += 10
            self.memoire -= 1
        else:
            gain_donnees = 5
            perte_batterie = 4
            if stade == "Octet":
                gain_donnees = 8      # 5 x 1.5 arrondi : un Octet a tres faim
            if stade == "Programme":
                perte_batterie = 3    # 4 / 1.5 arrondi : un Programme est sobre
            self.donnees += gain_donnees
            self.batterie -= perte_batterie
            self.humeur -= 3
            self.memoire -= 3
        self.borner_toutes()

        # --- 2) Reveil automatique quand la batterie est pleine -------
        if self.endormi and self.batterie >= MAX_STAT:
            self.endormi = False
            messages.append("Batterie pleine : Bytou se reveille tout seul.")

        # --- 3) Memoire saturee : risque d'attraper un bug ------------
        if self.memoire < SEUIL_MEMOIRE_CRITIQUE and not self.bug:
            if random.random() < RISQUE_BUG_MEMOIRE:
                self.bug = True
                messages.append("Memoire saturee : Bytou a attrape un BUG !")

        # --- 4) Consequences sur l'integrite (relations a seuils) -----
        if self.donnees > 80:
            self._blesser(5, "donnees")
            messages.append(self.nom + " reclame des donnees, il souffre.")
        if self.bug:
            self._blesser(8, "bug")
            messages.append("Le bug ronge l'integrite de " + self.nom + ".")
        if self.batterie <= MIN_STAT:
            self.endormi = True
            self._blesser(5, "batterie")
            messages.append("Batterie vide : mise en veille forcee.")
        if self.humeur < 20:
            self._blesser(2, "humeur")
            messages.append(self.nom + " est deprime.")

        # Si tout va bien, l'integrite remonte un peu.
        tout_au_vert = (
            self.donnees < 50
            and self.batterie > 30
            and self.humeur > 50
            and self.memoire > 50
            and not self.bug
        )
        if tout_au_vert:
            self.integrite += 3

        self.borner_toutes()
        return messages

    # -----------------------------------------------------------------
    # Conversion vers un dictionnaire (pour la sauvegarde JSON)
    # -----------------------------------------------------------------

    def vers_dictionnaire(self):
        """Transforme Bytou en dictionnaire simple, pret a etre ecrit en JSON."""
        return {
            "nom": self.nom,
            "donnees": self.donnees,
            "batterie": self.batterie,
            "humeur": self.humeur,
            "memoire": self.memoire,
            "integrite": self.integrite,
            "age": self.age,
            "endormi": self.endormi,
            "bug": self.bug,
            "degats": self.degats,
        }
