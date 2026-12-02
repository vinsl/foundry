# Raccourcis du projet. `make check` = ce que la CI vérifie.
# Couverture minimale exigée sur src/foundry (cahier des charges).
COV_MIN ?= 80

.PHONY: construire image image-scan install lint fmt test check plan wheel tf-fmt tf-validate tf-plan tf-state-check image-push lambdas-check oidc-check infra-scan lambdas-update build-check site atelier whoami

install:
	pip install --user -e '.[dev]'

lint:
	ruff check .
	ruff format --check .

fmt:
	ruff format .
	ruff check --fix .

test:
	pytest --cov=foundry --cov-report=term-missing --cov-fail-under=$(COV_MIN)

check: lint test

plan:
	python -m foundry plan examples/portfolio.json

construire:
	python -m orchestrator

wheel:
	python -m build --wheel

image:
	scripts/smoke_image.sh

image-scan:
	docker run --rm -v /var/run/docker.sock:/var/run/docker.sock aquasec/trivy:0.58.1 \
		image --severity HIGH,CRITICAL --exit-code 1 foundry-worker

tf-fmt:
	terraform -chdir=infra fmt -recursive

tf-validate:
	terraform -chdir=infra init -backend=false && terraform -chdir=infra validate

tf-state-check:
	scripts/check_state.sh

image-push:
	scripts/push_image.sh

lambdas-check:
	scripts/check_lambdas.sh

oidc-check:
	scripts/check_oidc.sh

infra-scan:
	scripts/scan_infra.sh

lambdas-update:
	scripts/update_lambdas.sh

build-check:
	scripts/check_build.sh

site:
	rm -rf dist && python -m build --wheel
	cd site && npm ci && npm run build && npm test

atelier:
	@echo "Atelier : http://localhost:4400/atelier/ (briques : make construire puis make site)"
	python -m http.server 4400 -d site

tf-plan:
	terraform -chdir=infra plan

whoami:
	aws sts get-caller-identity
