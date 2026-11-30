"""Validation par simulation du modèle « Beta à oubli » face à une moyenne mobile (graine fixe : résultats reproductibles).

Apprenants simulés : une vraie probabilité de réussite θ par compétence ; scores binaires tirés selon θ.
On mesure ce que la mission exige de distinguer : réussite ponctuelle et maîtrise durable."""
import random
from statistics import mean

from hokma_math import maitrise as mb
from hokma_math.moyenne_mobile import mettre_a_jour


def test_loi_beta_numerique():
    # Beta(1,1) uniforme ; Beta(2,2) symétrique
    assert abs(mb.cdf_beta(0.3, 1, 1) - 0.3) < 1e-9
    assert abs(mb.quantile_beta(0.5, 2, 2) - 0.5) < 1e-6
    # Valeurs de référence calculées avec SciPy (scipy.stats.beta)
    assert abs(mb.quantile_beta(0.05, 10, 2) - 0.6356405107527575) < 1e-9
    assert abs(mb.cdf_beta(0.3, 2, 5) - 0.579825) < 1e-9
    assert abs(mb.quantile_beta(0.95, 3, 7) - 0.5496416495066101) < 1e-9


def test_une_reussite_isolee_n_est_pas_une_maitrise_durable():
    e = mb.observer(mb.Etat(), 1.0)
    assert e.moyenne > 0.6 and not e.durable
    lo, hi = e.intervalle()
    assert hi - lo > 0.5            # très incertain après une seule preuve


def test_reussites_regulieres_deviennent_durables_et_l_oubli_rouvre_l_incertitude():
    e = mb.Etat()
    for _ in range(10):
        e = mb.observer(e, 1.0)
    assert e.durable
    plus_tard = mb.oublier(e, 365)
    assert not plus_tard.durable
    assert plus_tard.intervalle()[1] - plus_tard.intervalle()[0] > e.intervalle()[1] - e.intervalle()[0]


def _simuler(graine: int = 7, apprenants: int = 400, preuves: int = 6):
    rnd = random.Random(graine)
    faux_durable_bayes = faux_maitrise_regles = vrais_faibles = 0
    erreurs_bayes, erreurs_regles, couverture = [], [], []
    for _ in range(apprenants):
        theta = rnd.random()
        e, m = mb.Etat(), 0.0
        for _ in range(preuves):
            s = 1.0 if rnd.random() < theta else 0.0
            e = mb.observer(e, s)
            m = mettre_a_jour(m, s)
        erreurs_bayes.append(abs(e.moyenne - theta))
        erreurs_regles.append(abs(m - theta))
        lo, hi = e.intervalle()
        couverture.append(lo <= theta <= hi)
        if theta < 0.55:
            vrais_faibles += 1
            faux_durable_bayes += e.durable
            faux_maitrise_regles += m >= 0.7
    return {"mae_bayes": mean(erreurs_bayes), "mae_regles": mean(erreurs_regles), "couverture": mean(couverture),
            "faux_durable_bayes": faux_durable_bayes / vrais_faibles, "faux_maitrise_regles": faux_maitrise_regles / vrais_faibles}


def test_simulation_comparative():
    r = _simuler()
    # Intervalle à 90 % bien calibré : la vraie valeur tombe dedans environ 9 fois sur 10.
    assert 0.85 <= r["couverture"] <= 0.97, r
    # Erreur moyenne pas plus mauvaise que le modèle en service.
    assert r["mae_bayes"] <= r["mae_regles"] + 0.01, r
    # Moins de « maîtrise » attribuée à tort à des apprenants faibles (θ < 0,55).
    assert r["faux_durable_bayes"] < r["faux_maitrise_regles"], r


def test_difficulte_item_refuse_sans_donnees():
    assert mb.difficulte_item(30, 50)["statut"] == "insuffisant"
    d = mb.difficulte_item(150, 300)
    assert d["statut"] == "estime" and abs(d["difficulte_logit"]) < 0.05

