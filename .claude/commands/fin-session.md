---
description: Clôturer la session et enregistrer la progression
---
1. Lance `make check` et note le résultat (vert / rouge + test en échec).
2. Demande à Vincent, en une seule question, la durée de code de la session si elle n'est pas évidente.
3. Mets à jour `PROGRESS.md` :
   - coche les cases réellement terminées (tests verts à l'appui) ;
   - ajoute une ligne au Journal : date · durée · fait · état des tests · prochaine action ;
   - mets à jour « Statut » (phase, heures consommées, dernière session) ;
   - réécris « Prochaine action » : une phrase actionnable, avec le fichier et la première commande à taper ;
   - ajoute toute décision prise à « Décisions », et tout chiffre réel mesuré à « Chiffres mesurés ».
4. Commit uniquement `PROGRESS.md` et `docs/` avec un message `chore(progress): <résumé>`, puis rappelle à Vincent de commiter son propre code s'il ne l'a pas fait.
5. Si c'est la fin d'un jour du planning, rappelle `/relecture` et `/entretien`, puis d'arrêter le codespace.
