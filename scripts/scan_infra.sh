#!/usr/bin/env bash
# Checkov sur infra/, avec les écarts de .checkov.yaml (écrit par Claude).
set -euo pipefail
docker run --rm -v "$PWD:/w" -w /w bridgecrew/checkov:3.2.334 -d infra --config-file .checkov.yaml --compact --quiet
