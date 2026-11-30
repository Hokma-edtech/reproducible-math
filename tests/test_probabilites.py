import math

import pytest

from hokma_math import probabilites as pr


@pytest.mark.parametrize("i,n,p", [(3, 10, 0.5), (3, 10, 0.45), (7, 12, 0.55)])
def test_ruine_du_joueur(i, n, p):
    exacte = pr.ruine_exacte(i, n, p)
    simulee = pr.ruine_simulee(i, n, p, essais=20000, graine=11)
    ecart_type = math.sqrt(exacte * (1 - exacte) / 20000)
    assert abs(simulee - exacte) < 4 * ecart_type          # tolérance de 4 écarts-types


def test_ruine_cas_limites():
    assert pr.ruine_exacte(0, 5, 0.3) == 0 and pr.ruine_exacte(5, 5, 0.3) == 1
    assert pr.ruine_exacte(2, 4, 0.5) == 0.5


def test_stationnaire_exacte_et_empirique():
    P = [[0.5, 0.5, 0.0], [0.25, 0.5, 0.25], [0.0, 0.5, 0.5]]
    pi = pr.stationnaire(P)
    assert pi == pytest.approx([0.25, 0.5, 0.25], abs=1e-10)           # solution exacte de πP = π
    assert sum(pi) == pytest.approx(1)
    assert pr.frequences_empiriques(P) == pytest.approx(pi, abs=0.01)  # théorème ergodique


def test_stationnaire_refuse_une_matrice_non_stochastique():
    with pytest.raises(ValueError):
        pr.stationnaire([[0.5, 0.6], [0.5, 0.5]])


def test_theoreme_d_arret_temps_borne():
    estimation = pr.arret_borne(essais=40000, graine=2)
    # X_T est borné par 5 en valeur absolue : écart-type de la moyenne ≤ 5/√n
    assert abs(estimation) < 4 * 5 / math.sqrt(40000)
