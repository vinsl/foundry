# PROGRESS — Foundry

## Statut
- Phase en cours : 0 — Mise en place
- Budget de code de Vincent : 30 h (5 jours × 6 h) · consommé : 0 h
- Dernière session : aucune

## Prochaine action
Phase 0, étape 1 : ouvrir le codespace, lancer `claude`, se connecter, puis taper `/reprendre`.

## Feuille de route

### Phase 0 — Mise en place (Claude fait, Vincent valide, ~1 h)
- [ ] Dépôt GitHub public `vinsl/foundry` créé et ce kit poussé
- [ ] Codespace ouvert dans VS Code, `make check` vert
- [ ] Claude Code connecté dans le codespace
- [ ] AWS SSO configuré (`docs/aws-setup.md`), `aws sts get-caller-identity` OK
- [ ] Alerte AWS Budgets à 5 $ créée (console, avant toute ressource)
- [ ] CI `ci.yml` verte sur `main`
- [ ] Délai d'inactivité du codespace réglé à 30 min (Paramètres GitHub > Codespaces)

### Jour 1 — Le cerveau (Vincent)
- [ ] `examples/portfolio.json` écrit à la main (≈ 31 tâches, dépendances)
- [ ] Modèle : `Job`, `WorkerType`, `Schedule` ; détection de cycle + tri de Kahn
- [ ] Algorithme naïf (topologique + premier worker libre)
- [ ] HEFT (rang ascendant, placement EFT, mémoire, concurrence, λ coût)
- [ ] Tests à la main + test Hypothesis (dépendances, mémoire, pas de chevauchement)
- [ ] `python -m foundry plan examples/portfolio.json` : Gantt ASCII + gain vs naïf
- [ ] Schéma `trace.json` confirmé (docs/trace-schema.md) ; couverture ≥ 80 % activée dans le Makefile

### Jour 2 — Les ouvriers (Vincent)
- [ ] Handlers `repo-stats`, `diagram`, `thumbnail`, `cv-pdf`, `chapter`, `manifest`, `scene-catalog`, `scene-assets`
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

### Plus tard
- [ ] Passage de GitHub Pages à S3 + CloudFront (+ domaine), via Terraform

## Chiffres mesurés
(gain HEFT vs naïf, durées, coût par construction — vraies valeurs uniquement)

## Décisions
- 2026-11-27 : monodépôt `vinsl/foundry` ; site servi d'abord sur `vinsl.github.io/foundry`, domaine racine au passage CloudFront.
- 2026-11-27 : site en Astro (collections Markdown) pour importer les chapitres simplement ; design en phase 7 seulement.
- 2026-11-27 : zones Vincent verrouillées en écriture pour Claude via `deny` dans `.claude/settings.json`.

## Journal
(une ligne par session : date · durée de code · fait · tests · prochaine action)
