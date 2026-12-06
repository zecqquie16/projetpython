"""Moteur de recherche par mots-clés (TD7).

Le moteur repose sur une matrice Documents x Termes construite à la main
(sans scikit-learn) et stockée au format creux scipy.sparse.csr_matrix, car
presque tous les coefficients valent 0.

Deux matrices sont construites :
    mat_TF      : nombre d'occurrences du mot j dans le document i
    mat_TFxIDF  : mat_TF pondérée par idf(j) = log(1 + N / df(j))

Une requête est transformée en vecteur sur le même vocabulaire, puis comparée
à chaque document par similarité cosinus.
"""

from collections import Counter

import numpy as np
import pandas as pd
from scipy.sparse import csr_matrix

from Texte import decouper_mots

COLONNES_RESULTAT = ["id", "score", "titre", "auteur", "source", "date", "url"]


class SearchEngine:
    """Moteur de recherche sur un Corpus (TD7, partie 3)."""

    def __init__(self, corpus):
        self.corpus = corpus
        self._construire()

    # ------------------------------------------------------------------
    # Construction (parties 1.1 à 1.4)
    # ------------------------------------------------------------------
    def _construire(self):
        """Construit vocab, mat_TF, mat_TFxIDF et les normes des lignes."""
        self.doc_ids = list(self.corpus.id2doc)  # ligne i de la matrice <-> doc_ids[i]
        self.nb_docs = len(self.doc_ids)

        # 1.1 vocabulaire : mots uniques, ordre alphabétique, un id par mot
        mots_par_doc = [decouper_mots(self.corpus.id2doc[i].texte) for i in self.doc_ids]
        mots = sorted({mot for liste in mots_par_doc for mot in liste})
        self.vocab = {mot: {"id": j, "occurrences": 0, "documents": 0}
                      for j, mot in enumerate(mots)}

        # 1.2 matrice TF : une entrée par couple (document, mot) présent
        lignes, colonnes, valeurs = [], [], []
        for i, liste in enumerate(mots_par_doc):
            for mot, nb in Counter(liste).items():
                lignes.append(i)
                colonnes.append(self.vocab[mot]["id"])
                valeurs.append(nb)
        self.mat_TF = csr_matrix((valeurs, (lignes, colonnes)),
                                 shape=(self.nb_docs, len(mots)), dtype=float)

        # 1.3 statistiques par mot, calculées à partir de la matrice
        occurrences = np.asarray(self.mat_TF.sum(axis=0)).ravel()
        documents = np.diff(self.mat_TF.tocsc().indptr)  # nb de lignes non nulles par colonne
        for mot, infos in self.vocab.items():
            infos["occurrences"] = int(occurrences[infos["id"]])
            infos["documents"] = int(documents[infos["id"]])

        # 1.4 TF x IDF. Lissage log(1 + N/df) : l'idf reste > 0 même pour un mot
        # présent dans tous les documents (cas fréquent : le mot-clé de la thématique).
        if len(mots):
            self.idf = np.log(1 + self.nb_docs / np.maximum(documents, 1))
        else:
            self.idf = np.zeros(0)
        self.mat_TFxIDF = self.mat_TF.multiply(self.idf).tocsr()

        # Normes euclidiennes des documents, pour le cosinus
        self._normes = {
            "tf": self._normes_lignes(self.mat_TF),
            "tfidf": self._normes_lignes(self.mat_TFxIDF),
        }

    @staticmethod
    def _normes_lignes(matrice):
        return np.sqrt(np.asarray(matrice.multiply(matrice).sum(axis=1)).ravel())

    # ------------------------------------------------------------------
    # Recherche (partie 2)
    # ------------------------------------------------------------------
    def _vecteur_requete(self, mots_cles, tfidf):
        """Transforme la requête en vecteur colonne creux sur le vocabulaire.

        Les mots absents du vocabulaire n'ont aucune coordonnée et sont ignorés.
        """
        compte = Counter(decouper_mots(mots_cles))
        colonnes, valeurs = [], []
        for mot, nb in compte.items():
            infos = self.vocab.get(mot)
            if infos is None:
                continue
            colonnes.append(infos["id"])
            valeurs.append(nb * (self.idf[infos["id"]] if tfidf else 1.0))
        return csr_matrix((valeurs, (colonnes, [0] * len(colonnes))),
                          shape=(len(self.vocab), 1), dtype=float)

    def search(self, mots_cles, n=10, tfidf=True):
        """Retourne les n documents les plus proches de la requête (DataFrame).

        mots_cles : chaîne de mots-clés tapée par l'utilisateur
        n         : nombre maximum de documents retournés
        tfidf     : True pour pondérer par TFxIDF, False pour le TF brut
        Seuls les documents de score > 0 sont retournés, triés par score décroissant.
        """
        # Si le corpus a changé depuis la construction, on reconstruit les matrices
        if self.corpus.ndoc != self.nb_docs:
            self._construire()

        vide = pd.DataFrame(columns=COLONNES_RESULTAT)
        if self.nb_docs == 0 or not self.vocab or n <= 0:
            return vide

        cle = "tfidf" if tfidf else "tf"
        matrice = self.mat_TFxIDF if tfidf else self.mat_TF
        requete = self._vecteur_requete(mots_cles, tfidf)
        norme_requete = np.sqrt(requete.multiply(requete).sum())
        if requete.nnz == 0 or norme_requete == 0:
            return vide  # aucun mot de la requête n'est connu

        produits = matrice.dot(requete).toarray().ravel()
        normes = self._normes[cle] * norme_requete
        scores = np.divide(produits, normes, out=np.zeros_like(produits), where=normes > 0)

        ordre = np.argsort(-scores, kind="stable")  # stable : égalités dans l'ordre du corpus
        ordre = [i for i in ordre[:n] if scores[i] > 0]

        lignes = []
        for i in ordre:
            doc_id = self.doc_ids[i]
            doc = self.corpus.id2doc[doc_id]
            lignes.append({
                "id": doc_id,
                "score": round(float(scores[i]), 4),
                "titre": doc.titre,
                "auteur": doc.auteur,
                "source": doc.getType(),
                "date": doc.date,
                "url": doc.url,
            })
        return pd.DataFrame(lignes, columns=COLONNES_RESULTAT)
