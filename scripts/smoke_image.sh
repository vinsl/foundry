#!/usr/bin/env bash
# Valide l'image Lambda (exercice Docker) : construit, lance avec l'émulateur Lambda,
# invoque un handler avec un événement vide. Succès = le handler est trouvé et s'exécute
# (il échoue sur l'événement vide : KeyError attendu, pas Runtime.ImportModuleError).
set -euo pipefail

IMAGE="${IMAGE:-foundry-worker}"
HANDLER="${HANDLER:-workers.repo_stats.handler}"
PORT="${PORT:-9000}"

docker build -t "$IMAGE" .
cid=$(docker run -d --rm -p "$PORT:8080" "$IMAGE" "$HANDLER")
trap 'docker stop "$cid" >/dev/null' EXIT

for _ in $(seq 1 20); do
    reponse=$(curl -s "http://localhost:$PORT/2015-03-31/functions/function/invocations" -d '{}') && break
    sleep 0.5
done

echo "$reponse"
if grep -q '"errorType": *"KeyError"' <<<"$reponse"; then
    echo "OK : l'image charge et exécute $HANDLER"
else
    echo "ÉCHEC : réponse inattendue (attendu : errorType KeyError)" >&2
    exit 1
fi
