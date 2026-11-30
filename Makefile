# Raccourcis du projet. `make check` = ce que la CI vérifie.
# Couverture minimale exigée sur src/foundry (cahier des charges).
COV_MIN ?= 80

.PHONY: install lint fmt test check plan wheel tf-fmt tf-validate tf-plan whoami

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

wheel:
	python -m build --wheel

tf-fmt:
	terraform -chdir=infra fmt -recursive

tf-validate:
	terraform -chdir=infra init -backend=false && terraform -chdir=infra validate

tf-plan:
	terraform -chdir=infra plan

whoami:
	aws sts get-caller-identity
