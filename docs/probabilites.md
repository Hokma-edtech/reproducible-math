# Trois résultats vérifiés numériquement

Chaque résultat est énoncé avec ses hypothèses, implémenté par sa formule exacte, puis confronté à une simulation de
Monte-Carlo à graine fixe avec une tolérance justifiée (plusieurs écarts-types de l'estimateur).

## 1. Ruine du joueur
Marche aléatoire sur $\{0, \dots, N\}$, pas $+1$ avec probabilité $p$, $-1$ sinon, absorbée en $0$ et $N$.
Partant de $i$, avec $r = (1-p)/p$ :
$$\mathbb{P}_i(\text{atteindre } N) = \begin{cases} \dfrac{1 - r^i}{1 - r^N} & p \ne \tfrac12,\\[4pt] \dfrac{i}{N} & p = \tfrac12. \end{cases}$$

## 2. Distribution stationnaire
Pour une chaîne de Markov finie, irréductible et apériodique de matrice $P$, il existe une unique loi $\pi$ telle que
$\pi P = \pi$, et $\mu P^n \to \pi$ pour toute loi initiale $\mu$. Les fréquences de passage d'une trajectoire
convergent aussi vers $\pi$ (théorème ergodique). Exemple testé : marche paresseuse sur trois états,
$\pi = (1/4, 1/2, 1/4)$.

## 3. Théorème d'arrêt de Doob
Si $(X_n)$ est une martingale et $T$ un temps d'arrêt **borné**, alors $\mathbb{E}[X_T] = \mathbb{E}[X_0]$.
Test : marche symétrique depuis 0, arrêtée en $\pm 5$ ou à l'instant 50.

Contre-exemple quand l'hypothèse tombe : arrêtée au premier passage en 1 (temps presque sûrement fini mais non borné,
et non intégrable), $X_T = 1$, donc $\mathbb{E}[X_T] = 1 \ne 0$.

Cours associés : [Probabilités avancées](https://academie.hokma.ci/parcours/probabilites-avancees),
[Probabilités et statistique inférentielle](https://academie.hokma.ci/parcours/probabilites-statistique-inferentielle).
