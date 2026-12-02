# site/ — portfolio

MVP (phase 6, écrit par Claude) : fonctionnel et volontairement nu. Le design (phase 7) revient à Vincent.

- `make site` à la racine : wheel, build Astro dans `site/dist`, test Pyodide.
- En local : `make construire` (ou l'artefact de la CI dans `build/run`), `make site`, puis `cd site && npm run dev`.
- Textes : `../content/chapters/*.md`. Styles : `src/styles/main.css`. Page : `src/pages/index.astro`.
- `src/components/MakingOf.astro` rejoue `trace.json` ; `Scene.astro` et `src/scripts/` pilotent la scène.
- Les briques `scene.json` (docs/scenes.md) sont publiées dans `data/bricks/` mais pas encore dessinées.
