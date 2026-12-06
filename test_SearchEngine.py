"""Tests unitaires du moteur de recherche (TD7), sans accès réseau.

Lancer :  python -m unittest test_SearchEngine -v
"""

import math
import unittest

from Corpus import Corpus
from Document import Document
from SearchEngine import SearchEngine

TEXTES = [
    "the cat sat on the mat",
    "the dog chased the cat",
    "dogs and dogs and more dogs",
    "quantum physics is hard",
]


def corpus_test():
    Corpus.reinitialiser()  # Singleton : on repart d'un corpus vide
    corpus = Corpus("test")
    for i, texte in enumerate(TEXTES):
        corpus.add_document(Document(f"doc{i}", f"auteur{i}", "2024-01-0%dT10:00:00Z" % (i + 1),
                                     f"http://x/{i}", texte))
    return corpus


class TestSearchEngine(unittest.TestCase):
    def setUp(self):
        self.corpus = corpus_test()
        self.moteur = SearchEngine(self.corpus)

    def test_vocabulaire_trie_et_sans_doublon(self):
        mots = list(self.moteur.vocab)
        self.assertEqual(mots, sorted(set(mots)))
        self.assertEqual([v["id"] for v in self.moteur.vocab.values()], list(range(len(mots))))

    def test_matrice_tf(self):
        self.assertEqual(self.moteur.mat_TF.shape, (4, len(self.moteur.vocab)))
        j = self.moteur.vocab["the"]["id"]
        self.assertEqual(self.moteur.mat_TF[0, j], 2)
        self.assertEqual(self.moteur.mat_TF[3, j], 0)

    def test_statistiques_vocab(self):
        self.assertEqual(self.moteur.vocab["the"]["occurrences"], 4)
        self.assertEqual(self.moteur.vocab["the"]["documents"], 2)
        self.assertEqual(self.moteur.vocab["dogs"]["occurrences"], 3)
        self.assertEqual(self.moteur.vocab["dogs"]["documents"], 1)

    def test_tfidf(self):
        j = self.moteur.vocab["quantum"]["id"]
        attendu = 1 * math.log(1 + 4 / 1)
        self.assertAlmostEqual(self.moteur.mat_TFxIDF[3, j], attendu)

    def test_search_classement(self):
        res = self.moteur.search("dogs", 3)
        self.assertEqual(res.iloc[0]["id"], 2)  # le seul document contenant "dogs"
        self.assertEqual(len(res), 1)           # les autres ont un score nul

    def test_search_cosinus_borne(self):
        res = self.moteur.search("the cat", 10)
        self.assertTrue((res["score"] <= 1.0001).all())
        self.assertEqual(set(res["id"][:2]), {0, 1})  # seuls docs contenant "the" et "cat"
        self.assertTrue(res["score"].is_monotonic_decreasing)

    def test_document_identique_a_la_requete(self):
        res = self.moteur.search(TEXTES[3], 1)
        self.assertEqual(res.iloc[0]["id"], 3)
        self.assertAlmostEqual(res.iloc[0]["score"], 1.0, places=3)

    def test_limite_n(self):
        self.assertEqual(len(self.moteur.search("the cat dog", 2)), 2)

    def test_mot_inconnu_ou_requete_vide(self):
        self.assertTrue(self.moteur.search("zzzzz", 5).empty)
        self.assertTrue(self.moteur.search("", 5).empty)
        self.assertTrue(self.moteur.search("123 !!!", 5).empty)

    def test_insensible_a_la_casse(self):
        self.assertEqual(list(self.moteur.search("CAT", 5)["id"]),
                         list(self.moteur.search("cat", 5)["id"]))

    def test_tf_brut(self):
        res = self.moteur.search("dogs", 5, tfidf=False)
        self.assertEqual(list(res["id"]), [2])

    def test_colonnes_dataframe(self):
        res = self.moteur.search("cat", 5)
        self.assertEqual(list(res.columns),
                         ["id", "score", "titre", "auteur", "source", "date", "url"])

    def test_corpus_modifie_apres_construction(self):
        self.corpus.add_document(Document("nouveau", "z", "2024-02-01T00:00:00Z", "u",
                                          "a brand new giraffe"))
        res = self.moteur.search("giraffe", 5)
        self.assertEqual(list(res["id"]), [4])

    def test_corpus_vide(self):
        Corpus.reinitialiser()
        moteur = SearchEngine(Corpus("vide"))
        self.assertTrue(moteur.search("cat", 5).empty)


if __name__ == "__main__":
    unittest.main()
