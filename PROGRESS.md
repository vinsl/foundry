# PROGRESS — Foundry

## Statut
- Phase en cours : 1 — Jour 1, le cerveau
- Budget de code de Vincent : 30 h (5 jours × 6 h) · consommé : 6 h
- Dernière session : 2026-11-27

## Prochaine action
Jour 1, HEFT : sur papier (15 min), calculer le rang ascendant des 5 tâches `robot` (`durée + max(rang des successeurs)`), les placer par rang décroissant sur S et M au plus tôt **fini**, comparer au naïf (3800). Première commande : `grep robot examples/portfolio.json`.

## Feuille de route

### Phase 0 — Mise en place (Claude fait, Vincent valide, ~1 h)
- [x] Dépôt GitHub public `vinsl/foundry` créé et ce kit poussé
- [x] Codespace ouvert dans VS Code, `make check` vert
- [x] Claude Code connecté dans le codespace
- [x] AWS SSO configuré (`docs/aws-setup.md`), `aws sts get-caller-identity` OK
- [x] Alerte AWS Budgets à 5 $ créée (console, avant toute ressource)
- [x] CI `ci.yml` verte sur `main`
- [x] Délai d’inactivité du codespace réglé à 30 min (Paramètres GitHub > Codespaces)

### Jour 1 — Le cerveau (Vincent)
- [x] `examples/portfolio.json` (36 tâches, dépendances ; voir Décisions)
- [x] Modèle : `Job`, `WorkerType`, `Schedule` ; détection de cycle + tri de Kahn
- [x] Algorithme naïf (topologique + premier worker libre)
- [ ] HEFT (rang ascendant, placement EFT, mémoire, concurrence, λ coût)
- [ ] Tests à la main + test Hypothesis (dépendances, mémoire, pas de chevauchement)
- [ ] `python -m foundry plan examples/portfolio.json` : Gantt ASCII + gain vs naïf
- [ ] Schéma `trace.json` confirmé (docs/trace-schema.md) ; couverture ≥ 80 % activée dans le Makefile

### Jour 2 — Les ouvriers (Vincent)
- [ ] Handlers `repo-stats`, `diagram`, `thumbnail`, `cv-pdf`, `chapter-scene`, `chapter`, `manifest`, `scene-catalog`, `scene-assets`
- [ ] Format de la description d'une scène et de `scene.json` fixé (docs/scenes.md)
- [ ] Image Lambda unique (Dockerfile) testée avec l'émulateur Lambda, scannée par Trivy

### Jour 3 — Terraform depuis zéro (Vincent)
- [ ] Backend S3 avec verrouillage ; ECR ; 3 Lambdas S/M/L (512 / 1769 / 3008 Mo)
- [ ] Rôles IAM moindre privilège ; fournisseur OIDC GitHub ; SSM (jeton GitHub) ; bucket S3 privé ; alarme CloudWatch
- [ ] `terraform apply` propre, `terraform destroy` testé une fois

### Jour 4 — Orchestrateur et CI de construction (Vincent)
- [ ] Orchestrateur : plan → invocations → mesures → relances → `trace.json`
- [ ] `build.yml` : tests, scans (Checkov, Trivy, Gitleaks), image → ECR, apply, construction, publication des briques
- [ ] Un push sur `main` produit une vraie trace

### Jour 5 — Apprentissage, scène, mesures (Vincent)
- [ ] Vitesses apprises des traces précédentes
- [ ] `scene_jobs(company, role, project)` (tâches de la scène recruteur)
- [ ] 5 vraies exécutions comparées au naïf, chiffres notés ici
- [ ] Wheel testé sous Pyodide (< 1 s pour planifier)
- [ ] README (schéma, chiffres, « Hand-written, AI-reviewed »), 3 ADR

### Bonus — Kubernetes dans la CI (½ jour, coupé en premier)
- [ ] Cluster kind dans la CI, une partie des ouvriers en pods

### Phase 6 — Portfolio MVP (Claude)
- [ ] Site statique minimal (Astro, collections Markdown) qui lit `content/chapters/*.md`
- [ ] Déploiement GitHub Pages (`pages.yml`) avec les briques et `trace.json`
- [ ] Making-of : replay brut de `trace.json` (sans design)
- [ ] Scène recruteur fonctionnelle : formulaire, Pyodide + wheel, mailto avec lien de scène

### Phase 7 — Design du portfolio (Claude, en dernier)
- [ ] Direction artistique (robot qui grandit), animations, responsive, accessibilité
- [ ] Scènes des chapitres soignées, dessinées et animées depuis `scene.json` (docs/scenes.md)

### Plus tard
- [ ] Passage de GitHub Pages à S3 + CloudFront (+ domaine), via Terraform

## Chiffres mesurés
(gain HEFT vs naïf, durées, coût par construction — vraies valeurs uniquement)

## Décisions
- 2026-11-27 : à la demande de Vincent, les tâches répétitives des chapitres `capteur`, `recherche`, `ecole`, `flotte` et `chef-d-orchestre` de `examples/portfolio.json` sont rédigées par Claude et copiées par Vincent (à mentionner honnêtement dans le README) ; `robot` et les tâches globales sont de Vincent.
- 2026-11-27 : `work` des tâches exprimé en millisecondes (estimations provisoires, remplacées par les mesures).
- 2026-11-27 : les scènes des chapitres sont la vitrine, à ne pas bâcler ; une tâche `chapter-scene` par chapitre les compose, le site les anime (ADR 0001, docs/scenes.md).
- 2026-11-27 : alertes AWS Budgets en place : un budget à 0 $ et un budget de 5 € (au lieu de 5 $).
- 2026-11-27 : monodépôt `vinsl/foundry` ; site servi d'abord sur `vinsl.github.io/foundry`, domaine racine au passage CloudFront.
- 2026-11-27 : site en Astro (collections Markdown) pour importer les chapitres simplement ; design en phase 7 seulement.
- 2026-11-27 : zones Vincent verrouillées en écriture pour Claude via `deny` dans `.claude/settings.json`.
- 2026-11-27 : les `Job` `robot` de `tests/test_workers.py` ont été recopiés par Claude depuis `examples/portfolio.json` (données seulement ; assertions et code par Vincent, avec relecture de Claude).

## Journal
(une ligne par session : date · durée de code · fait · tests · prochaine action)
- 2026-11-27 · 3,5 h · `Job`/`Jobs`, tri de Kahn et détection de cycle, `WorkerType`, `Placement`, `Schedule.makespan` · `make check` vert (6 tests, couverture 73 %, `workers.py` sans test) · algorithme naïf, sur papier d'abord
- 2026-11-27 · 2,5 h · algorithme naïf (`Schedule.schedule_maker` : dépendances, mémoire, démarrage à froid, worker au plus tôt) · `make check` vert (8 tests, couverture 98 % ; sans test : démarrage à froid non nul, aucun worker compatible) · HEFT, rangs sur papier
