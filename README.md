<div align="center">

# reproducible-math

**Ressources mathématiques reproductibles : modèles, démonstrations et vérifications numériques**
*Reproducible mathematics for learning science and probability teaching*

[![Tests](https://github.com/Hokma-edtech/reproducible-math/actions/workflows/ci.yml/badge.svg)](https://github.com/Hokma-edtech/reproducible-math/actions/workflows/ci.yml)
[![CodeQL](https://github.com/Hokma-edtech/reproducible-math/actions/workflows/codeql.yml/badge.svg)](https://github.com/Hokma-edtech/reproducible-math/actions/workflows/codeql.yml)
[![Licence : MIT](https://img.shields.io/badge/licence-MIT-blue)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-3776AB?logo=python&logoColor=white)](pyproject.toml)
[![Sans dépendance](https://img.shields.io/badge/d%C3%A9pendances-aucune-success)](pyproject.toml)

</div>

Chaque résultat est énoncé avec ses hypothèses, implémenté, puis vérifié : contre une bibliothèque de référence
(SciPy) ou contre une simulation à graine fixe, avec une tolérance justifiée. Tout se relance en une commande.

## Contenu

| Sujet | Énoncé | Vérification |
|---|---|---|
| [Modèle de maîtrise « Beta à oubli »](docs/modele-maitrise.md) | Maîtrise d'une compétence avec intervalle crédible et oubli | Quantiles Beta contre SciPy ; simulation de 400 apprenants : couverture, erreur, faux positifs |
| [Ruine du joueur](docs/probabilites.md#1-ruine-du-joueur) | Probabilité d'atteindre N | Monte-Carlo, tolérance à 4 écarts-types |
| [Distribution stationnaire](docs/probabilites.md#2-distribution-stationnaire) | Unicité et convergence | Solution exacte, itération de la puissance, fréquences empiriques |
| [Théorème d'arrêt](docs/probabilites.md#3-théorème-darrêt-de-doob) | E[X_T] = E[X₀] pour T borné, et contre-exemple | Monte-Carlo |

## Démarrer

```bash
git clone https://github.com/Hokma-edtech/reproducible-math.git
cd reproducible-math
pip install -e ".[test]"
python -m pytest -q
```

```python
from hokma_math.maitrise import Etat, observer

e = observer(Etat(), 1.0)          # une réussite
print(e.resume())                  # maîtrise élevée, intervalle large, pas « durable »
for _ in range(9):
    e = observer(e, 1.0)
print(e.resume())                  # intervalle resserré : maîtrise durable
```

## Pourquoi ce dépôt

```mermaid
flowchart LR
    Q[Question pédagogique] --> M[Modèle explicite et hypothèses]
    M --> I[Implémentation lisible]
    I --> V{Vérification}
    V -->|référence| S[SciPy, formule exacte]
    V -->|simulation| C[Monte-Carlo à graine fixe]
    S --> R[Résultat reproductible]
    C --> R
```

Le modèle de maîtrise est celui étudié pour le moteur adaptatif de [Hokma Académie](https://academie.hokma.ci), où la
validation d'une compétence reste une évaluation certifiante. Les résultats probabilistes accompagnent les parcours de
probabilités de la plateforme.

## Contribuer, sécurité, citation

[`CONTRIBUTING.md`](CONTRIBUTING.md) · [`SECURITY.md`](SECURITY.md) · [`CITATION.cff`](CITATION.cff) · [`CHANGELOG.md`](CHANGELOG.md)

---

<sub>Maintenu par <a href="https://academie.hokma.ci">Hokma Académie</a>, Abidjan.</sub>
