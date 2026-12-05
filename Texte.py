"""Fonctions de nettoyage et de découpage du texte (TD6, partie 2)."""

import re


def supprimer_balises(texte):
    """Remplace chaque balise HTML (<...>) par un espace.

    Le motif <[^>]*> veut dire : un '<', puis n'importe quels caractères
    sauf '>', puis un '>'.
    """
    return re.sub(r"<[^>]*>", " ", texte)


def nettoyer_texte(texte):
    """Retourne le texte en minuscules, sans balises, ponctuation, chiffres ni sauts de ligne."""
    texte = supprimer_balises(texte).lower()
    # On remplace tout ce qui n'est pas une lettre (accents compris) par un espace.
    texte = re.sub(r"[^a-zàâäçéèêëîïôöùûüÿœæ]", " ", texte)
    # On réduit les espaces multiples à un seul.
    return re.sub(r"\s+", " ", texte).strip()


def decouper_mots(texte):
    """Nettoie le texte puis le découpe en liste de mots."""
    return nettoyer_texte(texte).split()