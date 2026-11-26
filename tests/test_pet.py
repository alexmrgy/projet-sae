# -*- coding: utf-8 -*-
"""
tests/test_pet.py - Tests de validation du jeu Bytou (module unittest).

Lancement depuis la racine du projet :
    python -m unittest discover -s tests -v
"""

import builtins
import json
import os
import shutil
import sys
import tempfile
import unittest

# Les tests sont dans un sous-dossier : on ajoute la racine du projet au
# chemin de recherche des modules pour pouvoir importer pet, save, etc.
RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if RACINE not in sys.path:
    sys.path.insert(0, RACINE)

import display   # noqa: E402
import main      # noqa: E402
import minigame  # noqa: E402
import pet       # noqa: E402
import save      # noqa: E402


class TestBornage(unittest.TestCase):
    """Invariant principal : toute stat reste entre 0 et 100."""

    def test_fonction_borner(self):
        self.assertEqual(pet.borner(-10), 0)
        self.assertEqual(pet.borner(130), 100)
        self.assertEqual(pet.borner(42), 42)

    def test_borne_basse_en_nourrissant(self):
        # Donnees = 10 et un .txt enleve 15 : on doit tomber a 0, pas a -5.
        bytou = pet.Bytou("Test")
        bytou.donnees = 10
        bytou.nourrir(".txt")
        self.assertEqual(bytou.donnees, 0)

    def test_borne_haute_en_nettoyant(self):
        bytou = pet.Bytou("Test")
        bytou.memoire = 95
        bytou.nettoyer_cache()
        self.assertEqual(bytou.memoire, 100)

    def test_borne_haute_apres_de_nombreux_tours(self):
        # Meme apres 50 tours, aucune stat ne sort des bornes.
        bytou = pet.Bytou("Test")
        for _ in range(50):
            bytou.passer_tour()
        for valeur in (bytou.donnees, bytou.batterie, bytou.humeur,
                       bytou.memoire, bytou.integrite):
            self.assertGreaterEqual(valeur, 0)
            self.assertLessEqual(valeur, 100)


class TestVeille(unittest.TestCase):
    """En mode veille, les actions de soin sont refusees."""

    def setUp(self):
        self.bytou = pet.Bytou("Test")
        self.bytou.endormi = True

    def test_nourrir_refuse(self):
        accepte, _ = self.bytou.nourrir(".txt")
        self.assertFalse(accepte)

    def test_jouer_refuse(self):
        accepte, _ = self.bytou.jouer(True)
        self.assertFalse(accepte)

    def test_nettoyer_refuse(self):
        accepte, _ = self.bytou.nettoyer_cache()
        self.assertFalse(accepte)

    def test_antivirus_refuse(self):
        self.bytou.bug = True
        accepte, _ = self.bytou.lancer_antivirus()
        self.assertFalse(accepte)
        self.assertTrue(self.bytou.bug)  # le bug n'a pas ete soigne

    def test_action_refusee_ne_change_rien(self):
        # Une action refusee ne doit modifier aucune statistique.
        avant = self.bytou.vers_dictionnaire()
        self.bytou.nourrir(".exe")
        self.bytou.nettoyer_cache()
        self.assertEqual(self.bytou.vers_dictionnaire(), avant)

    def test_reveil_bascule(self):
        self.bytou.basculer_veille()
        self.assertFalse(self.bytou.endormi)
        self.bytou.basculer_veille()
        self.assertTrue(self.bytou.endormi)

    def test_reveil_automatique_batterie_pleine(self):
        self.bytou.batterie = 95
        self.bytou.passer_tour()
        self.assertEqual(self.bytou.batterie, 100)
        self.assertFalse(self.bytou.endormi)

    def test_batterie_vide_endort_de_force(self):
        bytou = pet.Bytou("Test")
        bytou.batterie = 2
        bytou.passer_tour()
        self.assertEqual(bytou.batterie, 0)
        self.assertTrue(bytou.endormi)


class TestNourritures(unittest.TestCase):
    """Effets de chacun des 4 types de fichiers."""

    def setUp(self):
        self.bytou = pet.Bytou("Test")
        self.bytou.donnees = 100
        self.bytou.memoire = 100
        self.bytou.humeur = 50
        # On neutralise le hasard pour que les tests soient previsibles.
        self.hasard_original = pet.random.random
        pet.random.random = lambda: 0.99  # valeur haute : jamais de bug

    def tearDown(self):
        pet.random.random = self.hasard_original

    def test_txt(self):
        self.bytou.nourrir(".txt")
        self.assertEqual(self.bytou.donnees, 85)
        self.assertEqual(self.bytou.memoire, 98)
        self.assertEqual(self.bytou.humeur, 50)

    def test_jpg(self):
        self.bytou.nourrir(".jpg")
        self.assertEqual(self.bytou.donnees, 75)
        self.assertEqual(self.bytou.memoire, 92)
        self.assertEqual(self.bytou.humeur, 53)

    def test_mp3(self):
        self.bytou.nourrir(".mp3")
        self.assertEqual(self.bytou.donnees, 80)
        self.assertEqual(self.bytou.memoire, 94)
        self.assertEqual(self.bytou.humeur, 60)

    def test_exe_sans_bug(self):
        self.bytou.nourrir(".exe")
        self.assertEqual(self.bytou.donnees, 55)
        self.assertEqual(self.bytou.memoire, 85)
        self.assertEqual(self.bytou.humeur, 55)
        self.assertFalse(self.bytou.bug)

    def test_exe_peut_donner_un_bug(self):
        pet.random.random = lambda: 0.0  # valeur basse : le bug se declenche
        _, message = self.bytou.nourrir(".exe")
        self.assertTrue(self.bytou.bug)
        self.assertIn("BUG", message)

    def test_fichier_inconnu_refuse(self):
        accepte, _ = self.bytou.nourrir(".pdf")
        self.assertFalse(accepte)
        self.assertEqual(self.bytou.donnees, 100)

    def test_rassasie_refuse_le_fichier(self):
        self.bytou.donnees = 0
        self.bytou.humeur = 50
        accepte, _ = self.bytou.nourrir(".txt")
        self.assertTrue(accepte)       # le tour passe quand meme
        self.assertEqual(self.bytou.donnees, 0)
        self.assertEqual(self.bytou.humeur, 45)


class TestMaladie(unittest.TestCase):
    """Le bug : apparition, degats, guerison."""

    def setUp(self):
        self.hasard_original = pet.random.random

    def tearDown(self):
        pet.random.random = self.hasard_original

    def test_memoire_saturee_donne_un_bug(self):
        bytou = pet.Bytou("Test")
        bytou.memoire = 10
        pet.random.random = lambda: 0.0
        bytou.passer_tour()
        self.assertTrue(bytou.bug)

    def test_memoire_pleine_ne_donne_pas_de_bug(self):
        bytou = pet.Bytou("Test")
        bytou.memoire = 100
        pet.random.random = lambda: 0.0
        bytou.passer_tour()
        self.assertFalse(bytou.bug)

    def test_bug_fait_baisser_integrite(self):
        bytou = pet.Bytou("Test")
        bytou.bug = True
        bytou.integrite = 50
        bytou.passer_tour()
        self.assertLessEqual(bytou.integrite, 42)

    def test_antivirus_soigne(self):
        bytou = pet.Bytou("Test")
        bytou.bug = True
        bytou.humeur = 50
        accepte, _ = bytou.lancer_antivirus()
        self.assertTrue(accepte)
        self.assertFalse(bytou.bug)
        self.assertEqual(bytou.humeur, 40)

    def test_antivirus_sans_bug(self):
        bytou = pet.Bytou("Test")
        bytou.humeur = 50
        accepte, _ = bytou.lancer_antivirus()
        self.assertTrue(accepte)
        self.assertEqual(bytou.humeur, 48)


class TestStades(unittest.TestCase):
    """Evolution selon l'age."""

    def test_noms_des_stades(self):
        bytou = pet.Bytou("Test")
        for age, attendu in [(0, "Bit"), (4, "Bit"), (5, "Octet"),
                             (49, "Octet"), (50, "Script"), (149, "Script"),
                             (150, "Programme"), (399, "Programme"),
                             (400, "Legacy"), (1000, "Legacy")]:
            bytou.age = age
            self.assertEqual(bytou.stade(), attendu)

    def test_legacy_plafonne_integrite(self):
        bytou = pet.Bytou("Test")
        bytou.age = 400
        bytou.integrite = 100
        bytou.borner_toutes()
        self.assertEqual(bytou.integrite, 70)
        self.assertEqual(bytou.integrite_max(), 70)

    def test_octet_a_plus_faim(self):
        bytou = pet.Bytou("Test")
        bytou.age = 10          # stade Octet
        bytou.donnees = 0
        bytou.passer_tour()
        self.assertEqual(bytou.donnees, 8)

    def test_programme_economise_sa_batterie(self):
        bytou = pet.Bytou("Test")
        bytou.age = 200         # stade Programme
        bytou.batterie = 50
        bytou.passer_tour()
        self.assertEqual(bytou.batterie, 47)


class TestMort(unittest.TestCase):
    """Fin de partie quand l'integrite tombe a 0."""

    def test_integrite_zero_est_la_mort(self):
        bytou = pet.Bytou("Test")
        bytou.integrite = 0
        self.assertTrue(bytou.est_mort())

    def test_mort_par_bug(self):
        bytou = pet.Bytou("Test")
        bytou.integrite = 5
        bytou.bug = True
        bytou.passer_tour()
        self.assertEqual(bytou.integrite, 0)
        self.assertTrue(bytou.est_mort())
        self.assertIn("bug", bytou.cause_principale())

    def test_mort_par_negligence_totale(self):
        # Sans aucun soin, Bytou doit finir par mourir.
        bytou = pet.Bytou("Test")
        tours = 0
        while not bytou.est_mort() and tours < 500:
            bytou.passer_tour()
            tours = tours + 1
        self.assertTrue(bytou.est_mort())
        self.assertLess(tours, 120)

    def test_cause_inconnue_si_aucun_degat(self):
        bytou = pet.Bytou("Test")
        self.assertEqual(bytou.cause_principale(), "une cause inconnue")


class TestSauvegarde(unittest.TestCase):
    """Sauvegarde, chargement et cas particuliers du fichier JSON."""

    def setUp(self):
        # Chaque test travaille dans son propre dossier temporaire.
        self.dossier = tempfile.mkdtemp()
        self.chemin = os.path.join(self.dossier, "save.json")

    def tearDown(self):
        shutil.rmtree(self.dossier, ignore_errors=True)

    def _ecrire(self, contenu):
        with open(self.chemin, "w", encoding="utf-8") as fichier:
            fichier.write(contenu)

    def test_aller_retour(self):
        bytou = pet.Bytou("Virus01")
        bytou.donnees = 42
        bytou.batterie = 33
        bytou.humeur = 11
        bytou.memoire = 77
        bytou.integrite = 55
        bytou.age = 123
        bytou.endormi = True
        bytou.bug = True

        ok, _ = save.sauvegarder(bytou, self.chemin)
        self.assertTrue(ok)

        recharge, message = save.charger(self.chemin)
        self.assertIsNotNone(recharge)
        self.assertNotEqual(message, "")
        self.assertEqual(recharge.vers_dictionnaire(), bytou.vers_dictionnaire())

    def test_fichier_absent(self):
        bytou, message = save.charger(self.chemin)
        self.assertIsNone(bytou)
        self.assertEqual(message, "")  # pas de message d'erreur : c'est normal

    def test_fichier_corrompu(self):
        self._ecrire("{ ceci n est pas du JSON")
        bytou, message = save.charger(self.chemin)
        self.assertIsNone(bytou)
        self.assertIn("corrompu", message)

    def test_json_valide_mais_mauvais_format(self):
        self._ecrire("42")
        bytou, message = save.charger(self.chemin)
        self.assertIsNone(bytou)
        self.assertIn("invalide", message)

    def test_valeurs_hors_bornes_ramenees(self):
        self._ecrire(json.dumps({
            "nom": "Hors",
            "donnees": 500,
            "batterie": -70,
            "humeur": 1000,
            "memoire": -1,
            "integrite": 999,
            "age": -5,
        }))
        bytou, _ = save.charger(self.chemin)
        self.assertEqual(bytou.donnees, 100)
        self.assertEqual(bytou.batterie, 0)
        self.assertEqual(bytou.humeur, 100)
        self.assertEqual(bytou.memoire, 0)
        self.assertEqual(bytou.integrite, 100)
        self.assertEqual(bytou.age, 0)

    def test_champs_manquants_ou_de_mauvais_type(self):
        self._ecrire(json.dumps({"nom": "", "donnees": "beaucoup",
                                 "endormi": "oui", "bug": 1}))
        bytou, _ = save.charger(self.chemin)
        self.assertEqual(bytou.nom, "Bytou")      # nom vide -> nom par defaut
        self.assertEqual(bytou.donnees, 20)       # texte -> valeur par defaut
        self.assertFalse(bytou.endormi)           # "oui" n'est pas True
        self.assertFalse(bytou.bug)               # 1 n'est pas True

    def test_sauvegarde_legacy_reste_plafonnee(self):
        self._ecrire(json.dumps({"nom": "Vieux", "integrite": 100, "age": 500}))
        bytou, _ = save.charger(self.chemin)
        self.assertEqual(bytou.integrite, 70)

    def test_suppression(self):
        bytou = pet.Bytou("Test")
        save.sauvegarder(bytou, self.chemin)
        self.assertTrue(os.path.exists(self.chemin))
        save.supprimer(self.chemin)
        self.assertFalse(os.path.exists(self.chemin))
        save.supprimer(self.chemin)  # deux fois de suite : pas de plantage


class TestMiniJeu(unittest.TestCase):
    """Mini-jeu de mot de passe."""

    def test_lettres_bien_placees(self):
        self.assertEqual(minigame.lettres_bien_placees("code", "code"), 4)
        self.assertEqual(minigame.lettres_bien_placees("cade", "code"), 3)
        self.assertEqual(minigame.lettres_bien_placees("ping", "code"), 0)

    def test_saisie_valide(self):
        self.assertTrue(minigame.saisie_valide("code"))
        self.assertFalse(minigame.saisie_valide("cod"))     # trop court
        self.assertFalse(minigame.saisie_valide("codes"))   # trop long
        self.assertFalse(minigame.saisie_valide("cod3"))    # un chiffre

    def test_victoire(self):
        essais = iter(["root"])
        reussi = minigame.jouer_mot_de_passe(
            lire=lambda _: next(essais), ecrire=lambda _: None, secret="root")
        self.assertTrue(reussi)

    def test_defaite_apres_trois_essais(self):
        essais = iter(["code", "byte", "ping"])
        reussi = minigame.jouer_mot_de_passe(
            lire=lambda _: next(essais), ecrire=lambda _: None, secret="root")
        self.assertFalse(reussi)

    def test_saisie_invalide_ne_consomme_pas_d_essai(self):
        # Trois saisies invalides, puis trois essais valides : le jeu doit
        # encore accepter le 3e essai valide, donc trouver le mot.
        essais = iter(["12", "abcde", "cod3", "code", "byte", "root"])
        reussi = minigame.jouer_mot_de_passe(
            lire=lambda _: next(essais), ecrire=lambda _: None, secret="root")
        self.assertTrue(reussi)

    def test_tous_les_mots_ont_quatre_lettres(self):
        for mot in minigame.MOTS_DE_PASSE:
            self.assertTrue(minigame.saisie_valide(mot))


class TestSaisiesMenu(unittest.TestCase):
    """Le menu refuse proprement les saisies invalides."""

    def setUp(self):
        self.input_original = builtins.input

    def tearDown(self):
        builtins.input = self.input_original

    def _reponse(self, texte):
        """Remplace input() par une fonction qui renvoie toujours texte."""
        builtins.input = lambda *args: texte

    def test_choix_valides(self):
        for texte, attendu in [("1", 1), (" 7 ", 7), ("4", 4)]:
            self._reponse(texte)
            self.assertEqual(main.lire_choix(), attendu)

    def test_choix_invalides(self):
        for texte in ["", "abc", "0", "8", "-1", "3.5"]:
            self._reponse(texte)
            self.assertIsNone(main.lire_choix())

    def test_choix_fichier_invalide_annule_l_action(self):
        for texte in ["0", "5", "abc", ""]:
            self._reponse(texte)
            self.assertIsNone(main.choisir_fichier(ecrire=lambda _: None))

    def test_choix_fichier_valide(self):
        self._reponse("4")
        self.assertEqual(main.choisir_fichier(ecrire=lambda _: None), ".exe")


class TestAffichage(unittest.TestCase):
    """L'affichage ne doit jamais planter, quel que soit l'etat de Bytou."""

    def test_barres_aux_extremes(self):
        self.assertIn("[----------]", display.barre(0))
        self.assertIn("[##########]", display.barre(100))

    def test_couleur_inversee_pour_les_donnees(self):
        # Donnees = 100 (affame) doit etre rouge, pas vert.
        self.assertEqual(display.couleur_de(100, inverse=True), display.ROUGE)
        self.assertEqual(display.couleur_de(0, inverse=True), display.VERT)
        self.assertEqual(display.couleur_de(100), display.VERT)

    def test_un_dessin_par_stade_et_par_humeur(self):
        for stade in ["Bit", "Octet", "Script", "Programme", "Legacy"]:
            for humeur in display.VISAGES:
                lignes = display.dessin(stade, humeur)
                self.assertGreater(len(lignes), 0)
                # Toutes les marques doivent avoir ete remplacees.
                for ligne in lignes:
                    self.assertNotIn("YYY", ligne)
                    self.assertNotIn("MMMM", ligne)

    def test_dessins_en_ascii_pur(self):
        # Aucun caractere non-ASCII : c'est ce qui garantit un affichage
        # correct dans PowerShell sous Windows.
        for stade in ["Bit", "Octet", "Script", "Programme", "Legacy"]:
            for humeur in display.VISAGES:
                for ligne in display.dessin(stade, humeur):
                    ligne.encode("ascii")  # leve une exception si ce n'est pas ASCII

    def test_largeur_constante_des_variantes(self):
        # Les variantes d'un meme stade doivent avoir la meme largeur,
        # sinon les cadres seraient decales.
        for stade in ["Bit", "Octet", "Script", "Programme", "Legacy"]:
            largeurs = set()
            for humeur in display.VISAGES:
                lignes = display.dessin(stade, humeur)
                largeurs.add(tuple(len(ligne) for ligne in lignes))
            self.assertEqual(len(largeurs), 1)


if __name__ == "__main__":
    unittest.main()
