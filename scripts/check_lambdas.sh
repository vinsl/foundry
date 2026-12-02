#!/usr/bin/env bash
# Valide l'exercice « ECR, rôle, Lambdas » (jour 3) : invoque les 3 fonctions avec un événement vide.
set -euo pipefail

export AWS_REGION=eu-west-3
fail() { echo "KO : $1" >&2; exit 1; }
out=$(mktemp)
trap 'rm -f "$out"' EXIT

aws sts get-caller-identity >/dev/null || fail "session AWS expirée : aws sso login --use-device-code"

for spec in s:512 m:1769 l:3008; do
    fn="foundry-${spec%:*}"
    conf=$(aws lambda get-function-configuration --function-name "$fn" \
        --query '[MemorySize,Timeout]' --output text) || fail "$fn introuvable"
    [ "$conf" = "$(printf '%s\t900' "${spec#*:}")" ] || fail "$fn : mémoire ou délai inattendus ($conf)"
    aws lambda invoke --function-name "$fn" --payload '{}' --cli-binary-format raw-in-base64-out \
        "$out" >/dev/null || fail "$fn : invocation refusée"
    grep -q '"errorType": *"KeyError"' "$out" || fail "$fn : réponse inattendue : $(cat "$out")"
    echo "$fn : OK"
done

bucket=foundry-bricks-vinsl
blocked=$(aws s3api get-public-access-block --bucket "$bucket" --output text \
    --query 'PublicAccessBlockConfiguration.[BlockPublicAcls,IgnorePublicAcls,BlockPublicPolicy,RestrictPublicBuckets]')
[ "$(grep -o True <<<"$blocked" | wc -l)" -eq 4 ] || fail "bucket $bucket pas entièrement privé"

echo "OK : 3 Lambdas déployées, bucket des briques privé"
