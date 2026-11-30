"""Maîtrise avec incertitude (modèle « Beta à oubli »), modèle de maîtrise avec incertitude.

Pourquoi : une moyenne mobile donne une seule valeur. Une réussite isolée et dix réussites régulières peuvent produire des
maîtrises voisines ; on ne sait pas distinguer une réussite ponctuelle d'une maîtrise durable. Ici, chaque compétence
porte une loi Beta(α, β) sur la probabilité de réussir un item de difficulté nominale :

- moyenne  m = α / (α + β)  : maîtrise estimée ;
- intervalle crédible à 90 %  [q05, q95]  : incertitude ; il se resserre avec le nombre de preuves ;
- **maîtrise durable** : borne basse q05 ≥ seuil. Une réussite isolée ne suffit jamais.

Mise à jour par une preuve de score s ∈ [0, 1] et de poids w (poids de l'activité × facteur de difficulté) :
    α ← α + w·s,  β ← β + w·(1 − s).
Oubli : entre deux preuves, les pseudo-comptes sont escomptés vers l'a priori avec une demi-vie h jours :
    (α, β) ← a priori + (α − α₀, β − β₀) · 2^(−Δt / h).
Ainsi l'incertitude ré-augmente sans pratique, au lieu que la maîtrise s'effondre.

Hypothèses : réponses conditionnellement indépendantes sachant la maîtrise ; difficulté des items prise en compte par
un facteur fixe (pas de paramètres IRT calibrés : voir `difficulte_item`, qui refuse d'estimer sans données
suffisantes). Ce modèle estime une maîtrise ; il ne remplace pas une évaluation.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, replace

A_PRIORI = (1.0, 1.0)          # uniforme : aucune hypothèse sur le niveau avant la première preuve
DEMI_VIE_JOURS = 60.0
SEUIL_DURABLE = 0.6            # borne basse à 90 % requise pour parler de maîtrise durable
SEUIL_MAITRISE = 0.7           # moyenne requise pour « maîtrisé » (cohérent avec rules-v1)


@dataclass(frozen=True)
class Etat:
    alpha: float = A_PRIORI[0]
    beta: float = A_PRIORI[1]
    preuves: int = 0

    @property
    def moyenne(self) -> float:
        return self.alpha / (self.alpha + self.beta)

    def intervalle(self, niveau: float = 0.90) -> tuple[float, float]:
        q = (1 - niveau) / 2
        return quantile_beta(q, self.alpha, self.beta), quantile_beta(1 - q, self.alpha, self.beta)

    @property
    def durable(self) -> bool:
        return self.moyenne >= SEUIL_MAITRISE and self.intervalle()[0] >= SEUIL_DURABLE

    def resume(self) -> dict:
        lo, hi = self.intervalle()
        return {"maitrise": round(self.moyenne, 3), "intervalle_90": [round(lo, 3), round(hi, 3)],
                "incertitude": round(hi - lo, 3), "preuves": self.preuves, "durable": self.durable}


def oublier(e: Etat, jours: float, demi_vie: float = DEMI_VIE_JOURS) -> Etat:
    if jours <= 0:
        return e
    k = 2 ** (-jours / demi_vie)
    return replace(e, alpha=A_PRIORI[0] + (e.alpha - A_PRIORI[0]) * k, beta=A_PRIORI[1] + (e.beta - A_PRIORI[1]) * k)


def facteur_difficulte(score: float, diff_activite: int, diff_competence: int) -> float:
    """Même convention que rules-v1 : réussir plus difficile compte davantage, échouer plus difficile pénalise moins."""
    ecart = diff_activite - diff_competence
    f = 1 + 0.15 * ecart if score >= 0.5 else 1 - 0.15 * ecart
    return max(0.4, min(1.6, f))


def observer(e: Etat, score: float, poids: float = 1.0, diff_activite: int = 3, diff_competence: int = 3) -> Etat:
    s = max(0.0, min(1.0, score))
    w = max(0.0, poids) * facteur_difficulte(s, diff_activite, diff_competence)
    return Etat(alpha=e.alpha + w * s, beta=e.beta + w * (1 - s), preuves=e.preuves + 1)


# ------------------------------------------------------------------------------------- loi Beta (sans dépendance)

def _betacf(a: float, b: float, x: float) -> float:
    """Fraction continue de la fonction bêta incomplète (Numerical Recipes, Lentz modifié)."""
    tiny, qab, qap, qam = 1e-30, a + b, a + 1, a - 1
    c, d = 1.0, 1 - qab * x / qap
    d = 1 / (d if abs(d) > tiny else tiny)
    h = d
    for m in range(1, 300):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1 + aa * d
        d = 1 / (d if abs(d) > tiny else tiny)
        c = 1 + aa / c if abs(1 + aa / c) > tiny else tiny
        h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1 + aa * d
        d = 1 / (d if abs(d) > tiny else tiny)
        c = 1 + aa / c if abs(1 + aa / c) > tiny else tiny
        delta = d * c
        h *= delta
        if abs(delta - 1) < 3e-12:
            break
    return h


def cdf_beta(x: float, a: float, b: float) -> float:
    if x <= 0:
        return 0.0
    if x >= 1:
        return 1.0
    ln = math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b) + a * math.log(x) + b * math.log(1 - x)
    if x < (a + 1) / (a + b + 2):
        return math.exp(ln) * _betacf(a, b, x) / a
    return 1 - math.exp(ln) * _betacf(b, a, 1 - x) / b


def quantile_beta(p: float, a: float, b: float) -> float:
    lo, hi = 0.0, 1.0
    for _ in range(60):
        mid = (lo + hi) / 2
        if cdf_beta(mid, a, b) < p:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


# ------------------------------------------------------------------------------------- difficulté des items

MIN_REPONSES_ITEM = 200      # en dessous, aucune difficulté n'est publiée comme estimée


def difficulte_item(reussites: int, reponses: int) -> dict:
    """Difficulté empirique d'un item (échelle logit, type Rasch à niveau moyen fixé), avec garde-fou d'effectif.
    Tant que l'effectif est insuffisant, la difficulté nominale fixée par l'auteur reste la seule utilisée."""
    if reponses < MIN_REPONSES_ITEM:
        return {"statut": "insuffisant", "reponses": reponses, "minimum": MIN_REPONSES_ITEM}
    p = (reussites + 0.5) / (reponses + 1)          # correction de continuité
    se = 1 / math.sqrt(reponses * p * (1 - p))
    return {"statut": "estime", "reponses": reponses, "taux_reussite": round(p, 3),
            "difficulte_logit": round(math.log((1 - p) / p), 3), "erreur_type": round(se, 3)}


def depuis_historique(preuves: list[tuple], maintenant) -> Etat:
    """preuves : (date, score, poids, difficulté activité, difficulté compétence), dans l'ordre chronologique."""
    e, derniere = Etat(), None
    for date, score, poids, da, dc in preuves:
        if derniere is not None:
            e = oublier(e, (date - derniere).total_seconds() / 86400)
        e = observer(e, score, poids, da, dc)
        derniere = date
    if derniere is not None:
        e = oublier(e, (maintenant - derniere).total_seconds() / 86400)
    return e
