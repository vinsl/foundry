# Scènes des chapitres (la vitrine)

Exigence : c'est ce que le visiteur voit et juge. Aucune scène bâclée. Décision : [ADR 0001](adr/0001-scene-composee-par-les-ouvriers.md).

## Qui fait quoi
- **Vincent** : une petite description par chapitre (lieu, durée, stack, affiches voulues). Format et emplacement à fixer.
- **Ouvrier `chapter-scene`** : compose et place les éléments à partir de cette description et des sorties de `diagram`, `thumbnail`, `repo-stats`. Sortie : `scene.json` (+ couches SVG éventuelles). Première version : éléments avec position et taille.
- **Site (phase 7)** : dessin, effet 3D, animations.

## Éléments d'une scène
- Le robot du projet, en représentation simple.
- Le robot qui représente Vincent, qui évolue d'un chapitre à l'autre.
- Le lieu en effet 3D, à l'image de la structure, avec un autre robot collègue.
- Des affiches au mur : images clés du projet (diagramme d'architecture, courbes).
- Un tableau avec les stats importantes.
- Le robot du projet en action dans la pièce.
- Le nom de l'entreprise ou du lieu, la durée.
- La stack technique, cumulée de chapitre en chapitre.
- Des traces du chantier des ouvriers (conteneurs vides, échafaudages, échelles, débris), qui annoncent la révélation.

## Référence : Rimuel (chapitre `robot`)
- Lieu : labo à l'esprit startup, avec un robot ingénieur collègue.
- Action : le robot du stage se déplace et suit des balles jaunes.
- Affiches : diagramme d'architecture, courbe de progression de l'apprentissage du modèle.
- Cartouche : Rimuel, avril à juin 2025.

## Honnêteté
- Écrire « scène composée par l'ouvrier … », pas « dessinée ».
- Stats et courbes : vraies données uniquement. Sans les données, pas de courbe.
- Vérifier le droit de publier les images de chaque projet.
- Chapitre confidentiel (`capteur`) : décor et affiches génériques, aucun chiffre ni détail.
- Ne pas écrire « optimisé le firmware » (Rimuel).
