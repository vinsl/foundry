# Démarrage (à lire une fois, ~30 min)

## 1. Créer le dépôt
1. Sur GitHub : nouveau dépôt **public** `vinsl/foundry`, vide (sans README).
2. Sur ton ordinateur, dans le dossier décompressé du kit :
   ```bash
   git init -b main && git add . && git commit -m "chore: kit de démarrage Foundry"
   git remote add origin https://github.com/vinsl/foundry.git && git push -u origin main
   ```
   `CLAUDE.local.md` n'est pas poussé (il est dans `.gitignore`) : copie-le à la main dans le codespace à l'étape 3.

## 2. Ouvrir le codespace dans VS Code
1. Dans VS Code : extension **GitHub Codespaces**, puis palette > « Codespaces: Create New Codespace » > `vinsl/foundry` > machine 2 cœurs.
2. La première création prend quelques minutes (Python, Node, Claude Code, AWS CLI, Terraform, Docker, kubectl).
3. Coût : le forfait gratuit GitHub donne 120 cœurs-heures par mois, soit 60 h sur une machine 2 cœurs. C'est suffisant pour les 30 h de code. **Arrête le codespace après chaque session** et règle l'arrêt automatique à 30 min (github.com > Settings > Codespaces).

## 3. Dans le codespace
```bash
make check          # doit être vert (1 test de fumée)
claude              # connexion à ton compte Claude au premier lancement
```
Puis dans Claude Code : `/reprendre`. Claude te guide pour la phase 0 (AWS SSO, budget, CI).

## 4. Les commandes de Claude Code
| Commande | Quand |
|---|---|
| `/reprendre` | au début de chaque session |
| `/fin-session` | à la fin de chaque session (enregistre la progression et commit) |
| `/indice <problème>` | quand tu bloques : indice gradué, jamais la solution |
| `/relecture [chemin]` | en fin de journée : relecture senior sans réécriture |
| `/entretien` | en fin de journée : 5 questions d'entretien, corrigées |
| `/setup <tâche>` | toute tâche de mise en place hors de ton code |

## 5. Le verrou « écrit à la main »
`.claude/settings.json` interdit à Claude d'éditer `src/foundry/`, `tests/`, `examples/`, `workers/`, `infra/` et `build.yml`. Si un jour tu veux lever le verrou sur un fichier, retire toi-même la règle `deny` correspondante et note-le dans `PROGRESS.md` > Décisions.
