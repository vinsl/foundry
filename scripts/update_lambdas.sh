#!/usr/bin/env bash
# Pointe les 3 Lambdas sur l'image `latest` d'ECR, par digest (écrit par Claude).
set -euo pipefail

REGION=eu-west-3
account=$(aws sts get-caller-identity --query Account --output text)
digest=$(aws ecr describe-images --region "$REGION" --repository-name foundry-worker \
    --image-ids imageTag=latest --query 'imageDetails[0].imageDigest' --output text)
image="$account.dkr.ecr.$REGION.amazonaws.com/foundry-worker@$digest"

for size in s m l; do
    aws lambda update-function-code --region "$REGION" --function-name "foundry-$size" \
        --image-uri "$image" --query FunctionName --output text
done
for size in s m l; do
    aws lambda wait function-updated --region "$REGION" --function-name "foundry-$size"
done
