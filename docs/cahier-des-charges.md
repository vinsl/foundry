# Foundry — cahier des charges (version du 27.11.2026)

Source de vérité éditable : le document « Foundry : cahier des charges et planning » (claude.ai).
Ce fichier en est la copie de travail pour Claude Code. Toute divergence : le dernier choix de Vincent noté dans `PROGRESS.md` > Décisions l'emporte.

## 1. En bref
Le portfolio raconte l'histoire d'un robot qui grandit (Vincent). Les chapitres du passé sont **figés** (un blog lu de haut en bas, chacun avec son dépôt ou son rapport). Au dernier chapitre, le visiteur découvre que tout ce qu'il vient de lire a été fabriqué par une équipe de robots ouvriers orchestrée par le robot de Vincent. Puis il peut **écrire la suite** : il saisit une entreprise, un poste et un type de projet, les ouvriers construisent une nouvelle scène, il peut perturber la construction, puis il envoie la proposition par mail.

- **Le passé, construit pour de vrai** : à chaque push sur `main`, 6 à 8 workers AWS Lambda hétérogènes fabriquent les briques du portfolio, réparties par l'ordonnanceur Python de Vincent. Le making-of rejoue cette vraie construction.
- **L'avenir, simulé honnêtement** : la scène du recruteur est planifiée dans le navigateur (Pyodide) par le même code Python, avec les vitesses mesurées sur les vraies Lambdas. Aucun appel à AWS pendant une visite.
- **Budget** : 5 jours × 6 h de code pour Vincent ; < 1 $/mois d'AWS (estimation à vérifier) ; aucune ressource AWS publique.

## 2. Cadrage
Objectifs :
1. Ordonnanceur Python écrit à la main : tâches dépendantes, workers hétérogènes, échecs. Gain face au naïf mesuré sur de vraies exécutions et publié tel quel.
2. Exécution réelle sur AWS à chaque push sur `main` : briques du portfolio + `trace.json`.
3. Python pur (bibliothèque standard) pour tourner à l'identique dans Pyodide.
4. Réviser en construisant : Terraform, IAM/OIDC, Lambda, images de conteneur/ECR, S3, CloudWatch, CI/CD.

Non-objectifs : le front (fait par Claude, en dernier) ; une API publique ou un appel à AWS pendant la visite (v2 éventuelle avec captcha et quotas) ; multi-utilisateur ; VPC ; cluster Kubernetes permanent ; optimalité prouvée.

Règle main/IA : tout le code de `src/foundry/`, `workers/`, `infra/`, `tests/`, `examples/` et `.github/workflows/build.yml` est écrit par Vincent. L'IA relit sans réécrire. README : « Hand-written, AI-reviewed ».

## 3. Expérience du visiteur (tout dans le navigateur)
1. **Chapitres figés** : Pellenc, Rimuel, UTS, l'école (Condorcet), la flotte et l'infra. Chacun est mis en scène (voir [scenes.md](scenes.md)) : c'est la vitrine du projet. Chacun porte en bas une ligne grise écrite à la construction : « Schéma généré par l'ouvrier M-2 en 3,1 s ».
2. **La révélation** : « Tout ce que tu viens de lire a été construit par mon équipe. » Replay animé de la vraie dernière construction (une ligne par ouvrier, vraies durées) + bandeau de preuve (date, commit, temps total, coût, lien vers le run CI).
3. **À toi d'écrire la suite** : entreprise, poste, type de projet.
   - Entreprise cherchée dans un catalogue d'environ 100 entrées (nom, couleur primaire, secteur), sans logos ; inconnue = couleur neutre + nom saisi sur l'enseigne.
   - Poste → décor par mots-clés : DevOps/SRE/cloud = salle de serveurs ; embarqué = labo ; ML/data = mur de courbes ; robotique = atelier ; non compris = scène par défaut (bureau d'ingénieur).
4. **Construction de la scène** : tâches (décor, enseigne, robot dans son nouveau rôle, équipe, légende, assemblage) réparties par le code Python de Vincent, vitesses calibrées sur les vraies Lambdas. Mention : « Simulation calibrée sur la construction réelle du … ».
5. **Perturbation** : faire tomber un ouvrier ; il redémarre après quelques secondes (comme un pod), le robot replanifie. Compteurs : plan vs naïf.
6. **Proposition** : bouton « Envoyer cette proposition à Vincent » → `mailto:` pré-rempli + lien qui recrée la scène (paramètres dans l'URL). Aucun serveur.

## 4. Modèle et algorithmes
- Tâches : id, type, chapitre, travail estimé, mémoire minimale, dépendances (DAG).
- Types de workers : Lambdas S/M/L (512 / 1769 / 3008 Mo) ; vitesse, prix par seconde, concurrence max, démarrage à froid. Vitesses apprises des traces précédentes.
- Durée(tâche, type) = travail / vitesse + démarrage à froid éventuel.
- Contraintes dures : dépendances, mémoire minimale, concurrence max par type, 15 min max par tâche Lambda.
- Objectif : min C_max + λ · Σ coût ; λ réglé par le visiteur dans la scène.
- Algorithmes : 1) naïf (topologique, premier worker libre) ; 2) HEFT (rang ascendant, placement à la fin au plus tôt, coût via λ) ; 3) replanification des tâches restantes sur panne, 2 relances max ; 4) bonus : recherche locale (déplacer/échanger).

## 5. Tâches de construction (36)
| Type | Nb | Rôle | Mémoire min | Dépend de |
|---|---|---|---|---|
| repo-stats | 4 | stats d'un dépôt via l'API GitHub | S | — |
| diagram | 6 | schéma SVG d'un chapitre (Graphviz, depuis un `.dot`) | S | — |
| thumbnail | 6 | images d'un chapitre en plusieurs tailles (Pillow) | M | — |
| cv-pdf | 1 | CV LaTeX générique → PDF public sans téléphone | L | — |
| chapter-scene | 6 | compose la scène d'un chapitre (`scene.json`, ADR 0001) | à mesurer | diagram, thumbnail, repo-stats du chapitre |
| chapter | 6 | assemble les briques d'un chapitre (JSON) | S | ses briques, dont chapter-scene |
| manifest | 1 | manifeste final + vérification d'intégrité (hachages) | S | tout |
| scene-catalog | 1 | catalogue entreprises + mots-clés des postes (`scenes.json`) | S | — |
| scene-assets | 5 | éléments SVG d'un décor (serveurs, labo, data, atelier, défaut) | M | — |

Règle d'honnêteté : jamais de `sleep` ; si trop rapide, ajouter du vrai travail.

## 6. Architecture
Push sur `main` → GitHub Actions (OIDC) : 1) tests, ruff, Checkov, Trivy, Gitleaks ; 2) build image, push ECR, `terraform apply` ; 3) `foundry plan` puis dispatch vers les Lambdas ; 4) récupère briques + `trace.json` depuis S3 → publie le site statique (GitHub Pages). Orchestrateur dans la CI ; Step Functions = bonus.

## 7. Exigences non fonctionnelles
- Sécurité : pas de Function URL ni d'API Gateway ; rôle CI via OIDC restreint à `vinsl/foundry` + `main` ; moindre privilège (CI : invoke des 3 fonctions, put sur un préfixe S3, push ECR ; Lambdas : lire leur paramètre SSM, écrire leurs briques) ; jeton GitHub en SSM SecureString ; Gitleaks.
- Coût : offre gratuite Lambda ; ECR ≈ 0,10 $/Go/mois ; concurrence réservée 3 par fonction ; Budgets 5 $ ; expiration S3 30 jours.
- Qualité : pytest ≥ 80 % sur `foundry/` ; test Hypothesis (aucun plan ne viole dépendance ou mémoire) ; Checkov, Trivy, Gitleaks ; logs JSON CloudWatch, alarme d'erreurs, tableau de bord des durées.

## 8. Contrat avec le portfolio
1. Paquet `foundry` (wheel, stdlib) : `plan(jobs, workers, params) -> Schedule`.
2. `trace.json` (schéma : `docs/trace-schema.md`).
3. `scene_jobs(company, role, project) -> list[Job]`.
4. `scenes.json` produit par `scene-catalog`.
5. Un `scene.json` par chapitre, produit par `chapter-scene` (format à fixer).

## 9. Critères d'acceptation
- Push sur `main` → construction complète < 10 min + `trace.json` publié.
- Aucune ressource AWS publique.
- Gain vs naïf mesuré sur ≥ 5 vraies exécutions, publié tel quel.
- Test par propriétés vert.
- Wheel sous Pyodide : une construction ou une scène planifiée en < 1 s.
- Budget actif, coût du mois < 1 $.
- README : schéma, chiffres, 3 ADR, « Hand-written, AI-reviewed ».
- Scène recruteur sans appel réseau vers AWS ; poste non reconnu = scène par défaut ; entreprise inconnue = couleur neutre ; mailto avec lien de scène.
- Texte saisi : 40 caractères max, affiché en texte brut (jamais en HTML).

## 10. Risques
| Risque | Parade |
|---|---|
| LaTeX lourd dans l'image Lambda | Tectonic ; sinon compiler le CV dans une étape CI à part (ADR) |
| Tâches trop rapides | Plus de vrai travail, jamais de `sleep` |
| Démarrages à froid dominants | Les modéliser explicitement |
| Débordement des 30 h | Couper : bonus Kubernetes, recherche locale, Step Functions, tableau de bord |
