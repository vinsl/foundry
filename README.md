# Foundry

A heterogeneous-worker scheduler that builds my portfolio on AWS Lambda on every push, then lets you write the next chapter of my story in your browser.

```mermaid
flowchart LR
  push[push on main] --> verify[tests, Gitleaks, Checkov, Trivy]
  verify -->|OIDC, no long-lived key| ecr[(ECR image)]
  ecr --> orch[orchestrator in CI<br/>HEFT, retries, replanning]
  orch --> lambdas[Lambda S / M / L]
  lambdas --> s3[(private S3 bricks)]
  s3 --> trace[trace.json + bricks]
  trace --> site[static site<br/>GitHub Pages]
  site --> pyodide[same Python scheduler<br/>in the browser]
```

## What it does
- 36 dependent tasks (diagrams, repo stats, CV in LaTeX, scenes…) on three Lambda sizes.
- Scheduling written in pure Python: topological sort, naive list scheduling, HEFT, replanning after a failure.
- Task durations and worker speeds learned from previous real runs.
- No public AWS resource, no AWS call while you visit the site.

## Measured results
Five consecutive real builds, 2026-12-02, launched from a dev container. "Naive" is **computed** on the same measured durations, not executed, and does not pay network latency, which penalises HEFT in this comparison.

| Run | Previous traces | HEFT (measured) | Naive (computed) | HEFT cost | Naive cost |
|---|---|---|---|---|---|
| 1 (cold) | 0 | 7.7 s | 10.1 s | $0.00062 | $0.00062 |
| 2 | 1 | 3.5 s | 7.1 s | $0.00030 | $0.00031 |
| 3 | 2 | 3.3 s | 3.1 s | $0.00030 | $0.00026 |
| 4 | 3 | 3.5 s | 3.0 s | $0.00035 | $0.00028 |
| 5 | 4 | 3.2 s | 3.0 s | $0.00033 | $0.00028 |

Reading: HEFT is ahead in runs 1 and 2; in runs 3 to 5 the tasks are short and it does **not** beat the computed naive plan.

## Known limits
- HEFT has no insertion policy.
- Workers in `trace.json` are logical slots: AWS picks the physical instance.
- Scene tasks in the browser are estimates; only worker speeds are learned.
- Infrastructure is applied by hand ([ADR 0003](docs/adr/0003-la-ci-ne-fait-pas-terraform-apply.md)).

## Hand-written, AI-reviewed — partly
I wrote the scheduling core (naive, HEFT, replanning), three Lambda handlers and the Terraform code as exercises, some with substantial AI help. Everything else was written by AI (Claude Code): speed learning, recruiter scene, other workers, orchestrator, CI workflow, website, tooling, most tests and docs. Details in [`PROGRESS.md`](PROGRESS.md).

## Run it
```bash
make install check   # tests
make plan            # Gantt, naive vs HEFT (no AWS needed)
make construire      # real build (needs your own AWS account, see infra/)
make site            # website (needs Node)
```

Decisions: [ADR 0001](docs/adr/0001-scene-composee-par-les-ouvriers.md) · [ADR 0002](docs/adr/0002-trace-demarrage-a-froid.md) · [ADR 0003](docs/adr/0003-la-ci-ne-fait-pas-terraform-apply.md) · Spec: [cahier des charges](docs/cahier-des-charges.md)
