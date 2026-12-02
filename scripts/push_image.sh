#!/usr/bin/env bash
# Construit l'image des ouvriers et la pousse dans ECR (tag `latest`).
set -euo pipefail

REGION=eu-west-3
account=$(aws sts get-caller-identity --query Account --output text)
registry="$account.dkr.ecr.$REGION.amazonaws.com"

aws ecr get-login-password --region "$REGION" | docker login --username AWS --password-stdin "$registry"
# --provenance=false : Lambda refuse les manifestes d'attestation de buildx.
docker build --platform linux/amd64 --provenance=false -t "$registry/foundry-worker:latest" .
docker push "$registry/foundry-worker:latest"
