# Modèle de maîtrise « Beta à oubli »

## Problème
Une moyenne mobile des scores donne une valeur unique : une réussite isolée et dix réussites régulières peuvent
afficher des niveaux voisins. On ne distingue pas réussite ponctuelle et maîtrise durable.

## Modèle
Pour une compétence, la probabilité θ de réussir un item de difficulté nominale suit a priori $\mathrm{Beta}(1,1)$.
Une preuve de score $s \in [0,1]$ et de poids $w$ met à jour
$$\alpha \leftarrow \alpha + w\,s, \qquad \beta \leftarrow \beta + w\,(1-s).$$
Entre deux preuves séparées de $\Delta t$ jours, les pseudo-comptes sont escomptés vers l'a priori avec une demi-vie
$h = 60$ jours :
$$(\alpha - 1,\ \beta - 1) \leftarrow (\alpha - 1,\ \beta - 1)\cdot 2^{-\Delta t / h}.$$

Sorties : maîtrise $m = \alpha/(\alpha+\beta)$ ; intervalle crédible à 90 % $[q_{0{,}05}, q_{0{,}95}]$ ;
**maîtrise durable** si $m \ge 0{,}7$ et $q_{0{,}05} \ge 0{,}6$.

Les quantiles de la loi Beta sont calculés sans dépendance (fraction continue de Lentz, bissection) et vérifiés contre
SciPy à $10^{-9}$ près.

## Hypothèses et limites
- Réponses conditionnellement indépendantes sachant θ.
- Difficulté des items : facteur fixe ; aucun paramètre de théorie de réponse à l'item n'est calibré.
  `difficulte_item` refuse toute estimation sous 200 réponses.
- Scores partiels traités comme des fractions de succès.

## Validation par simulation
400 apprenants simulés par graine, θ ~ U(0,1), 6 preuves binaires chacun, comparés à une moyenne mobile (taux 0,35).
Le test `tests/test_maitrise.py` vérifie : couverture de l'intervalle entre 85 et 97 % ; erreur absolue moyenne pas
plus mauvaise que la moyenne mobile ; moins de maîtrises attribuées à tort aux apprenants faibles (θ < 0,55).
