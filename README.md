# Foundry

> Brouillon. Le README final (schéma, chiffres mesurés, ADR) est écrit au jour 5.

A heterogeneous-worker scheduler that builds my portfolio on AWS Lambda on every push, then lets you write the next chapter of my story in your browser.

**Who wrote what** : the scheduling core (naive, HEFT, replanning), three Lambda handlers and the Terraform code are my own exercises, some with substantial AI help. The rest (other workers, orchestrator, CI build workflow, tooling, most tests, docs) was written by AI (Claude Code). Details in [`PROGRESS.md`](PROGRESS.md).

- Spec : [`docs/cahier-des-charges.md`](docs/cahier-des-charges.md)
- Progress : [`PROGRESS.md`](PROGRESS.md)
