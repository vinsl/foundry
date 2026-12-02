#!/usr/bin/env bash
# Valide l'exercice `build.yml` (jour 4). Avant le push : syntaxe. Après : dernière exécution.
set -euo pipefail

file=.github/workflows/build.yml
fail() { echo "KO : $1" >&2; exit 1; }
[ -f "$file" ] || fail "$file absent"
docker run --rm -v "$PWD:/repo" -w /repo rhysd/actionlint:1.7.7 "$file" || fail "actionlint"
for word in 'id-token: write' checkov image-scan gitleaks image-push lambdas-update construire upload-artifact; do
    grep -v '^\s*#' "$file" | grep -qi -- "$word" || fail "étape ou réglage manquant : $word"
done
grep -qE 'AKIA|aws-access-key-id' "$file" && fail "clé AWS longue durée : utiliser OIDC"

head=$(git rev-parse HEAD)
run=$(gh run list --workflow build.yml --commit "$head" --limit 1 --json databaseId,conclusion \
    --jq '.[0] // empty | "\(.databaseId) \(.conclusion)"' 2>/dev/null) || run=''
[ -n "$run" ] || { echo "Syntaxe OK. Commit, push, puis relancer ce contrôle."; exit 1; }
read -r id conclusion <<<"$run"
[ "$conclusion" = success ] || fail "exécution $id : ${conclusion:-en cours} (gh run view $id --log-failed)"

tmp=$(mktemp -d)
gh run download "$id" --dir "$tmp" || fail "aucun artefact"
trace=$(find "$tmp" -name trace.json | head -1)
[ -n "$trace" ] || fail "trace.json absent de l'artefact"
grep -q "actions/runs/$id" "$trace" || fail "trace.json sans le lien de cette exécution"
echo "OK : push sur main -> vraie trace publiée (exécution $id)"
