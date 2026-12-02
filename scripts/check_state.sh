#!/usr/bin/env bash
# Valide l'exercice « état distant » (jour 3). Lecture seule côté AWS.
set -euo pipefail

BUCKET=foundry-tfstate-vinsl
fail() { echo "KO : $1" >&2; exit 1; }

aws sts get-caller-identity >/dev/null || fail "session AWS expirée : aws sso login --use-device-code"
aws s3api head-bucket --bucket "$BUCKET" >/dev/null || fail "bucket $BUCKET introuvable"
[ "$(aws s3api get-bucket-versioning --bucket "$BUCKET" --query Status --output text)" = Enabled ] \
  || fail "versionnage inactif"
aws s3api get-bucket-encryption --bucket "$BUCKET" >/dev/null || fail "chiffrement absent"
public=$(aws s3api get-public-access-block --bucket "$BUCKET" --output text \
  --query 'PublicAccessBlockConfiguration.[BlockPublicAcls,IgnorePublicAcls,BlockPublicPolicy,RestrictPublicBuckets]')
[ "$(echo "$public" | grep -o True | wc -l)" -eq 4 ] || fail "accès public pas entièrement bloqué"

grep -Eqs 'use_lockfile *= *true' infra/*.tf || fail "use_lockfile absent du backend"
terraform -chdir=infra init -input=false >/dev/null || fail "terraform init échoue dans infra/"
terraform -chdir=infra validate >/dev/null || fail "terraform validate échoue"
grep -Eq '"type": *"s3"' infra/.terraform/terraform.tfstate || fail "infra/ n'utilise pas le backend s3"

echo "OK : état distant S3 verrouillé, bucket privé, versionné et chiffré"
