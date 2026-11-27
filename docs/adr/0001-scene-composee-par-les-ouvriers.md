# ADR 0001 — La scène de chaque chapitre est composée par un ouvrier

- Date : 2026-11-27
- Statut : acceptée

## Contexte
Les scènes des chapitres sont la vitrine du portfolio : elles ne doivent pas être bâclées. Le visiteur ne voit pas les briques intermédiaires (vignettes, schémas, stats).
Leur contenu doit sortir, au moins en partie, de la construction réelle.

## Options envisagées
1. Scène entièrement faite dans le site (phase 7), sans tâche dédiée.
2. Un ouvrier compose la scène (données), le site la dessine et l'anime.
3. Un ouvrier rend la scène complète (images ou animation).

## Décision
Option 2 : une tâche `chapter-scene` par chapitre. La vitrine dépend vraiment des ouvriers, et la richesse visuelle reste hors du code de l'ordonnanceur.

## Conséquences
- 6 tâches de plus (36 au total, avec 4 `repo-stats`) et un handler de plus au jour 2, dans le même budget de 30 h.
- Graphe : `diagram`, `thumbnail`, `repo-stats` → `chapter-scene` → `chapter` → `manifest`.
- `trace.json` garde les mêmes champs ; seule une nouvelle valeur de `type` apparaît.
- La phase 7 doit dessiner et animer tout ce que décrit `scene.json`.
