"""Trois résultats classiques, chacun avec sa formule exacte et une simulation de Monte-Carlo à graine fixe.

1. Ruine du joueur : marche ±1 de probabilité p, partant de i, absorbée en 0 et N.
   P(atteindre N) = (1 − r^i) / (1 − r^N) avec r = (1 − p)/p si p ≠ 1/2, et i/N si p = 1/2.
2. Distribution stationnaire d'une chaîne de Markov finie irréductible apériodique : unique π, π P = π,
   limite de μ Pⁿ pour toute loi initiale μ.
3. Théorème d'arrêt de Doob : pour une martingale (Xₙ) et un temps d'arrêt T borné, E[X_T] = E[X₀].
   Contre-exemple quand T n'est pas borné : marche symétrique arrêtée en 1, E[X_T] = 1 ≠ 0 = E[X₀].
"""
from __future__ import annotations

import random


def ruine_exacte(i: int, n: int, p: float) -> float:
    if not 0 < i < n:
        return 0.0 if i <= 0 else 1.0
    if abs(p - 0.5) < 1e-15:
        return i / n
    r = (1 - p) / p
    return (1 - r ** i) / (1 - r ** n)


def ruine_simulee(i: int, n: int, p: float, essais: int = 20000, graine: int = 0) -> float:
    rnd, succes = random.Random(graine), 0
    for _ in range(essais):
        x = i
        while 0 < x < n:
            x += 1 if rnd.random() < p else -1
        succes += x == n
    return succes / essais


def stationnaire(P: list[list[float]], iterations: int = 10000, tol: float = 1e-13) -> list[float]:
    """Itération de la puissance à partir de la loi uniforme."""
    k = len(P)
    if any(abs(sum(l) - 1) > 1e-9 for l in P):
        raise ValueError("chaque ligne doit sommer à 1")
    mu = [1 / k] * k
    for _ in range(iterations):
        nu = [sum(mu[i] * P[i][j] for i in range(k)) for j in range(k)]
        if max(abs(a - b) for a, b in zip(mu, nu)) < tol:
            return nu
        mu = nu
    return mu


def frequences_empiriques(P: list[list[float]], pas: int = 200000, graine: int = 1) -> list[float]:
    rnd, k, x = random.Random(graine), len(P), 0
    compte = [0] * k
    for _ in range(pas):
        u, cumul = rnd.random(), 0.0
        for j in range(k):
            cumul += P[x][j]
            if u < cumul:
                x = j
                break
        compte[x] += 1
    return [c / pas for c in compte]


def arret_borne(horizon: int = 50, essais: int = 40000, graine: int = 2) -> float:
    """Marche symétrique depuis 0, arrêtée en ±5 ou à l'horizon (T borné) : estimation de E[X_T], qui vaut 0."""
    rnd, total = random.Random(graine), 0
    for _ in range(essais):
        x = 0
        for _ in range(horizon):
            if abs(x) == 5:
                break
            x += 1 if rnd.random() < 0.5 else -1
        total += x
    return total / essais
