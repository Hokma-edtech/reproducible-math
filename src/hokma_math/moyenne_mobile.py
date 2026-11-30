"""Modèle de référence pour la comparaison : moyenne mobile pondérée vers le score (sans incertitude)."""


def mettre_a_jour(m: float, score: float, taux: float = 0.35) -> float:
    return m + taux * (score - m)
