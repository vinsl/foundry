# PROGRESS — Foundry

## Statut
- Phase en cours : 7 — design (Vincent) ; site MVP publié
- Budget de code de Vincent : 30 h (5 jours × 6 h) · consommé : environ 15,5 h
- Dernière session : 2026-12-02

## Prochaine action
Juger l'atelier tour 6 (`make atelier`) : renvoyer code, « garder », « changer » (docs/design/protocole.md). Puis pousser `formation`, réécrire les textes `draft: true`.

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
- [x] HEFT (rang ascendant, placement EFT, mémoire, concurrence, λ coût)
- [x] Tests à la main + test Hypothesis (dépendances, mémoire, pas de chevauchement)
- [x] `python -m foundry plan examples/portfolio.json` : Gantt ASCII + gain vs naïf
- [x] Schéma `trace.json` confirmé (docs/trace-schema.md) ; couverture ≥ 80 % activée dans le Makefile

### Jour 2 — Les ouvriers (Vincent)
- [x] Handlers de Vincent : `repo-stats` (API externe), `manifest` (assemblage S3)
- [x] Handler de Vincent : `diagram` (outil binaire)
- [x] Claude : `thumbnail`, `chapter-scene`, `chapter`, `scene-catalog`, `scene-assets`, aiguilleur `workers/dispatch.py`
- [x] Claude : `cv-pdf` (source `cv/cv.tex`, pdfLaTeX dans l'image)
- [x] Format de la description d'une scène et de `scene.json` fixé (docs/scenes.md)
- [x] Image Lambda unique (Dockerfile) testée avec l'émulateur Lambda (`make image`)
- [x] Scan Trivy sans faille HIGH

### Jour 3 — Terraform depuis zéro (Vincent)
- [x] Backend S3 avec verrouillage ; ECR ; 3 Lambdas S/M/L (512 / 1769 / 3008 Mo)
- [x] Rôles IAM moindre privilège ; fournisseur OIDC GitHub ; SSM (jeton GitHub) ; bucket S3 privé ; alarme CloudWatch
- [x] `terraform apply` propre, `terraform destroy` testé une fois

### Jour 4 — Orchestrateur et CI de construction (Vincent)
- [x] Orchestrateur : plan → invocations → mesures → relances → `trace.json`
- [x] `build.yml` : tests, scans (Checkov, Trivy, Gitleaks), image → ECR, apply, construction, publication des briques
- [x] Un push sur `main` produit une vraie trace

### Jour 5 — Apprentissage, scène, mesures (Vincent)
- [x] Vitesses apprises des traces précédentes
- [x] `scene_jobs(company, role, project)` (tâches de la scène recruteur)
- [x] 5 vraies exécutions comparées au naïf, chiffres notés ici
- [x] Wheel testé sous Pyodide (< 1 s pour planifier)
- [x] README (schéma, chiffres, « Hand-written, AI-reviewed »), 3 ADR

### Bonus — Kubernetes dans la CI (½ jour, coupé en premier)
- [ ] Cluster kind dans la CI, une partie des ouvriers en pods

### Phase 6 — Portfolio MVP (Claude)
- [x] Site statique minimal (Astro, collections Markdown) qui lit `content/chapters/*.md`
- [ ] Déploiement GitHub Pages (`pages.yml`) avec les briques et `trace.json`
- [x] Making-of : replay brut de `trace.json` (sans design)
- [x] Scène recruteur fonctionnelle : formulaire, Pyodide + wheel, mailto avec lien de scène

### Phase 7 — Design du portfolio (Claude, en dernier)
- [ ] Direction artistique (robot qui grandit), animations, responsive, accessibilité
- [ ] Scènes des chapitres soignées, dessinées et animées depuis `scene.json` (docs/scenes.md)

### Plus tard
- [ ] Passage de GitHub Pages à S3 + CloudFront (+ domaine), via Terraform

## Chiffres mesurés
(gain HEFT vs naïf, durées, coût par construction — vraies valeurs uniquement)
- 2026-12-02, première construction complète sur le dépôt public (commit 4fa5dbe, lancée du codespace, un seul essai) : 36 tâches réussies en 10,7 s contre 11,2 s en naïf calculé (gain 5 %) ; 0,00100 $ contre 0,00098 $ ; 9 démarrages à froid, initialisation 0,21 s au plus.
- 2026-12-02, essai non publiable (un seul, instances déjà chaudes, lancé du codespace, dépôt de remplacement pour un `repo-stats`) : 36 tâches en 4,0 s contre 7,0 s en naïf calculé ; 0,00038 $ contre 0,00035 $.
- 2026-12-02, en local (pas sur Lambda) : compilation du CV 1,0 s ; image Lambda 1,49 Go.
- 2026-12-02, première construction par GitHub Actions (commit 28ea260, exécution 46956643753) : 6,2 s contre 7,3 s en naïf calculé (gain 15 %) ; 0,00064 $ contre 0,00062 $.
- 2026-12-02, 5 constructions réelles d'affilée (du codespace, `content/traces/local-*.json`), HEFT mesuré / naïf calculé : 7,7/10,1 s (à froid) ; 3,5/7,1 ; 3,3/3,1 ; 3,5/3,0 ; 3,2/3,0. HEFT ne bat pas le naïf sur les 3 dernières (tâches courtes, latence réseau comptée pour HEFT seulement).
- 2026-12-02 : wheel sous Pyodide (Node) : scène planifiée avec panne en 17 ms.

## Décisions
- 2026-12-02 : atelier tour 6, sur retours de Vincent (style du tour 5 rejeté) : fond sombre à particules, scène compacte éclairée qui se fond dans le noir, palette 70/15/5 (neutres, ivoire, ocre), matières satinées sans contour, robot de face (grosse tête, œil-objectif, oreilles ocre), collègues = robots gris d'autres modèles, ramasseur de balles piloté (braquage, freinage, aspiration). Réalisation de Claude.
- 2026-12-02 : atelier tour 5, sur retours de Vincent : 3 robots originaux au choix (R1 bidon, R2 enclume, R3 poche de coulée), vus de profil, une pièce bien visible par niveau ; rendu mat à 3 tons et trait d'encre (plus de reflets ni de lueurs) ; collègues = personnes (6 à UTS) ; décor réduit à l'essentiel, textures 2048 px ; défilement : un geste = un chapitre, seuil bas. Réalisation de Claude.
- 2026-12-02 : design figé par Vincent (atelier, tour 4) : L1 (lumière chaude tamisée), Tektur + Onest, 15 px, robot V4 à visière, ocre #D98A4E, disposition S1 galerie. Pas de projecteurs ni de bloom ; défilement libre, une scène fixe avec fondu au noir entre chapitres ; une identité visuelle par chapitre ; robot qui gagne un équipement par niveau (7 niveaux). Choix de Vincent, réalisation de Claude.
- 2026-11-27 : à la demande de Vincent, les tâches répétitives des chapitres `capteur`, `recherche`, `ecole`, `flotte` et `chef-d-orchestre` de `examples/portfolio.json` sont rédigées par Claude et copiées par Vincent (à mentionner honnêtement dans le README) ; `robot` et les tâches globales sont de Vincent.
- 2026-11-27 : `work` des tâches exprimé en millisecondes (estimations provisoires, remplacées par les mesures).
- 2026-11-27 : les scènes des chapitres sont la vitrine, à ne pas bâcler ; une tâche `chapter-scene` par chapitre les compose, le site les anime (ADR 0001, docs/scenes.md).
- 2026-11-27 : alertes AWS Budgets en place : un budget à 0 $ et un budget de 5 € (au lieu de 5 $).
- 2026-11-27 : monodépôt `vinsl/foundry` ; site servi d'abord sur `vinsl.github.io/foundry`, domaine racine au passage CloudFront.
- 2026-11-27 : site en Astro (collections Markdown) pour importer les chapitres simplement ; design en phase 7 seulement.
- 2026-11-27 : zones Vincent verrouillées en écriture pour Claude via `deny` dans `.claude/settings.json`.
- 2026-11-27 : les `Job` `robot` de `tests/test_workers.py` ont été recopiés par Claude depuis `examples/portfolio.json` (données seulement ; assertions et code par Vincent, avec relecture de Claude).
- 2026-11-30 : nouveau partage, pour finir plus vite et préparer le code en direct. Vincent écrit le Python algorithmique, un exemplaire de chaque type de handler, Terraform/IAM et le workflow principal ; Claude écrit les répétitions, le Gantt, les rendus et les tests annexes, Vincent relit. Remplace la règle « zone Vincent » pour ces parties (à mentionner honnêtement dans le README).
- 2026-11-30 : λ coût : score = fin + λ × prix × durée ; λ = 0 par défaut (temps seul).
- 2026-11-30 : le démarrage à froid compte dans le temps mais pas dans le coût (simplification ; facturation Lambda de l'initialisation à vérifier).
- 2026-11-30 : le naïf utilise la même concurrence par instance que HEFT, pour une comparaison à machines égales.
- 2026-11-30 : flotte de la CLI (`src/foundry/__main__.py`), hypothèses posées par Claude et provisoires jusqu'au jour 5 : vitesse = mémoire / 1769 plafonnée à 1, prix = Go de mémoire, 3 instances par type, démarrage à froid 500 ms.
- 2026-11-30 : à la demande de Vincent, nouveau fonctionnement (CLAUDE.md §2) : Vincent ne code que des exercices (un par concept), Claude fait le reste, corrections comprises ; `/relecture` et `/entretien` supprimées ; Dockerfile passé à Vincent (exercice Docker). Remplace le partage précédent.
- 2026-11-30 : limite de 15 min par tâche et planning remis à zéro à chaque appel, écrits par Claude dans `workers.py`, avec leurs tests.
- 2026-11-30 : HEFT sans politique d'insertion (une tâche se place après la dernière de son instance) ; à dire tel quel dans le README.
- 2026-12-01 : « un handler de chaque type » = trois familles : API externe (`repo-stats`, fait), assemblage depuis S3 (`manifest`), outil binaire (`diagram`) ; Claude écrit les autres handlers. Entrée de `manifest` (clés attendues dans `expected`) fixée par Claude.
- 2026-12-01 : `CMD` du Dockerfile corrigé par Claude (`manifest.handler` → `workers.repo_stats.handler`) ; `.dockerignore`, `scripts/smoke_image.sh`, cibles `make image` et `make image-scan` (Trivy lancé via Docker) écrits par Claude.
- 2026-12-01 : scan Trivy rouge à cause de l'image de base AWS (10 failles HIGH, `dnf upgrade` sans effet faute de paquet corrigé) ; à relancer plus tard, sinon `.trivyignore` justifié dans le README.
- 2026-12-02 : Graphviz ajouté par Claude (image Lambda, devcontainer, `ci.yml`), squelette et test de `diagram` aussi ; scan Trivy vert après mise à jour ciblée avec `--releasever=latest` (remplace la note du 2026-12-01).
- 2026-12-02 : `diagram` écrit par Vincent ; import de `subprocess` et lecture du résultat corrigés par Claude.
- 2026-12-02 : les 3 Lambdas S/M/L ont le même handler `workers.dispatch.handler`, qui aiguille selon `event["type"]` ; chaque handler renvoie `{id, key}`.
- 2026-12-02 : pour Terraform (jour 3), les Lambdas ont besoin de lire `sources/*` et `bricks/*`, lister le bucket et écrire `bricks/*`.
- 2026-12-02 : catalogue d'entreprises (`workers/data/scenes.json`) rédigé par Claude, couleurs approximatives de mémoire, sans logos.
- 2026-12-02 : CV dans `cv/cv.tex` (fourni par Vincent), mentions suisses retirées et police à 9,8 pt par Claude ; compilé par pdfLaTeX de TeX Live dans l'image unique (pas de Tectonic) ; PDF refusé s'il contient un numéro de téléphone. Image : environ 1,5 Go.
- 2026-12-02 : tout le graphique (scènes, descriptions `content/scenes/`, dessin) est à Claude et attend la fin ; d'abord le process et un design MVP.

- 2026-12-02 : `infra/bootstrap` et `infra/backend.tf` écrits par Vincent ; références au bucket et version du provider corrigées sur indications de Claude. Scripts de validation et squelettes par Claude.

- 2026-12-02 : `ecr.tf`, `s3.tf`, `iam.tf`, `lambda.tf` écrits par Vincent avec une aide importante de Claude (code de `lambda.tf`, `s3.tf` et statements IAM fournis).

- 2026-12-02 : la CI ne lance pas `terraform apply` (il lui faudrait des droits IAM larges) : elle pousse l’image et met à jour le code des fonctions ; l’infra s’applique en local. Écart avec le cahier des charges §6. Jeton GitHub créé à la main en SSM, hors de l’état Terraform.

- 2026-12-02 : `oidc.tf` et `alarm.tf` écrits par Vincent ; politique du rôle CI fournie par Claude.

- 2026-12-02 : `Schedule.replan` écrit par Vincent ; démarrage à froid après panne et ordre par rang HEFT corrigés par Claude. L’orchestrateur est à Claude (hors exercices, CLAUDE.md §2).

- 2026-12-02 : orchestrateur (`orchestrator/`) écrit par Claude. Les workers de la trace sont des emplacements logiques (AWS choisit l’instance) ; `start_s` = réception de la réponse moins la durée mesurée par Lambda. La durée réelle inclut la latence réseau, pas le naïf calculé (comparaison défavorable à HEFT).
- 2026-12-02 : `content/repos.json`, `content/diagrams/` et `content/scenes/` rédigés par Claude, provisoires, à relire par Vincent ; aucune image dans `content/sources/`, les tâches `thumbnail` produisent un index vide.

- 2026-12-02 : avant publication, historique réécrit (ancien `.claude/commands/entretien.md` retiré, adresse des commits remplacée par l’adresse noreply GitHub) ; anciennes exécutions Actions supprimées ; dépôt `vinsl/foundry` rendu public.

- 2026-12-02 : scripts `scan_infra`, `update_lambdas`, `check_build` et `.checkov.yaml` (écarts Checkov justifiés) écrits par Claude. Publication des briques au jour 4 = artefact Actions ; Pages en phase 6.
- 2026-12-02 : `build.yml` écrit par Claude à la demande de Vincent (verrou retiré par Vincent) ; ce n’est pas un exercice fait par Vincent. ARN du rôle CI dans la variable de dépôt `AWS_ROLE_ARN`.

- 2026-12-02 : à la demande de Vincent, fin des exercices : vitesses apprises, `scene_jobs`, flotte, site MVP, déploiement Pages, README et ADR 0003 écrits par Claude. Bonus Kubernetes coupé. Phase 7 (design) à Vincent.
- 2026-12-02 : textes des chapitres = brouillons de Claude tirés des faits (`draft: true`). `trace.json`, briques et CV publiés avec le site ; adresse mail du CV public dans le `mailto:`.
- 2026-12-02 : chapitre `formation` (double master) ajouté en tête, brouillon de Claude, sans brique (il faudrait des tâches dans `examples/portfolio.json`).

## Journal
(une ligne par session : date · durée de code · fait · tests · prochaine action)
- 2026-11-27 · 3,5 h · `Job`/`Jobs`, tri de Kahn et détection de cycle, `WorkerType`, `Placement`, `Schedule.makespan` · `make check` vert (6 tests, couverture 73 %, `workers.py` sans test) · algorithme naïf, sur papier d'abord
- 2026-11-27 · 2,5 h · algorithme naïf (`Schedule.schedule_maker` : dépendances, mémoire, démarrage à froid, worker au plus tôt) · `make check` vert (8 tests, couverture 98 % ; sans test : démarrage à froid non nul, aucun worker compatible) · HEFT, rangs sur papier
- 2026-11-30 · 2 h · HEFT (rang ascendant, placement au plus tôt fini, concurrence par instance, λ coût) ; sur `robot`, 3300 contre 3800 en naïf (simulé, vitesses égales) · `make check` vert (12 tests, couverture 97 % ; sans test : choix début/fin à vitesses différentes, coût d'une tâche démarrant après 0, aucun worker compatible) · revoir le partage et le planning
- 2026-11-30 · 0,5 h · concurrence du naïf et son test (Vincent) ; test Hypothesis, CLI `plan` et Gantt ASCII (Claude) ; sur `portfolio.json`, HEFT 10,8 s contre 15,3 s en naïf, gain 30 % (simulé, vitesses provisoires) · `make check` vert (19 tests, couverture 98 %) · tri de Kahn de mémoire (non fait)
- 2026-11-30 · 0 h · limite de 15 min et double appel, nouveau fonctionnement, squelette et test de `repo-stats` (Claude) · `make check` vert (25 tests, 2 xfail attendus, couverture 99 %) · écrire le handler `repo-stats`
- 2026-12-01 · environ 2 h · handlers `repo-stats` et `manifest` (pagination S3, SHA-256), Dockerfile de l'image Lambda · `make check` vert (29 tests, `make image` OK) ; Trivy rouge (image de base) · handler `diagram` (Graphviz)
- 2026-12-02 · environ 1 h · handler `diagram` (Vincent) ; autres handlers, aiguilleur, `cv-pdf`, CV et scan Trivy (Claude) · `make check` vert (46 tests, couverture 99 %), `make image` et Trivy verts · Terraform : état distant
- 2026-12-02 · environ 3 h · Terraform jour 3 : état distant, ECR, bucket, 3 Lambdas, rôles, OIDC, jeton SSM, alarmes, `destroy` puis reconstruction · `make check` vert (46 tests, couverture 99 %), `tf-state-check`, `lambdas-check` et `oidc-check` OK · orchestrateur (jour 4)
- 2026-12-02 · environ 1 h · `Schedule.replan` (Vincent) ; orchestrateur, audit et mise en public, première construction réelle (Claude) · `make check` vert (58 tests, couverture 99 %), `make construire` 36/36 · exercice `build.yml`
- 2026-12-02 · 0 h · `build.yml`, scans et scripts de CI (Claude), verrou retiré par Vincent · `make check` vert (58 tests, couverture 99 %), syntaxe `build.yml` OK, jamais exécuté sur GitHub · variable `AWS_ROLE_ARN`, push, `make build-check`
- 2026-12-02 · 0 h · jour 5 et phase 6 (Claude) · `make check` vert, `make site` et scène testée dans Chromium ; pas encore publié · activer Pages et pousser
- 2026-12-02 · 0 h (Vincent) · atelier de design tours 5 et 6 par Claude (protocole, `make atelier`, fond à particules, robot de face, collègues robots, ramasseur piloté) · `make check` vert (71 tests, couverture 98 %) · retours de Vincent sur le tour 6
