"""Tests des fonctions de nettoyage de texte (TD6)."""

import unittest

from Texte import decouper_mots, nettoyer_texte, supprimer_balises


class TestTexte(unittest.TestCase):
    def test_supprimer_balises(self):
        self.assertEqual(supprimer_balises("a<i>b</i>c").replace(" ", ""), "abc")

    def test_balise_avec_attributs(self):
        self.assertNotIn("<", supprimer_balises('<a href="http://x.org">lien</a>'))

    def test_minuscules_et_ponctuation(self):
        self.assertEqual(nettoyer_texte("Bonjour, Le Monde !"), "bonjour le monde")

    def test_chiffres_et_sauts_de_ligne(self):
        self.assertEqual(nettoyer_texte("covid19\nest  là"), "covid est là")

    def test_accents_conserves(self):
        self.assertEqual(nettoyer_texte("Été à l'école"), "été à l école")

    def test_decouper_mots(self):
        self.assertEqual(decouper_mots("<p>Un test, deux mots</p>"), ["un", "test", "deux", "mots"])

    def test_texte_vide(self):
        self.assertEqual(decouper_mots(""), [])


if __name__ == "__main__":
    unittest.main()