"""Fonctions de nettoyage et de découpage du texte (TD6, partie 2)."""

import re

# Mots très fréquents mais qui n'apprennent rien sur le sujet.
# Comme nettoyer_texte() remplace l'apostrophe par un espace, "don't" donne "don" et "t" :
# on ajoute donc aussi ces restes (s, t, don, isn...).
MOTS_VIDES = frozenset("""
a about after all also an and any are as at be been but by can could did do does don for from
had has have he her his how i if in into is isn it its just me more most my no not of on one or
our out over s she so some such t than that the their them then there these they this to up
was we were what when which who will with would you your
le la les un une des du de et en à au aux est sont dans pour que qui pas sur ce se ne il elle
nous vous ils elles avec plus par mais ou où son sa ses leur leurs cette ces c d j l m n qu y
""".split())
def supprimer_balises(texte):
    """Remplace chaque balise HTML (<...>) par un espace.
    """
    return re.sub(r"<[^>]*>", " ", texte)


def nettoyer_texte(texte):
    """Retourne le texte en minuscules, sans balises, ponctuation, chiffres ni sauts de ligne."""
    texte = supprimer_balises(texte).lower()
    texte = re.sub(r"[^a-zàâäçéèêëîïôöùûüÿœæ]", " ", texte)
    return re.sub(r"\s+", " ", texte).strip() 
    """supprime les doubles espaces"""


def decouper_mots(texte):
    """Nettoie le texte puis le découpe en liste de mots."""
    return nettoyer_texte(texte).split()

"""cas non traité: l'apostrophe qui est remplacée par un espace"""