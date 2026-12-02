"""`python -m orchestrator` : construction réelle sur les Lambdas (écrit par Claude).

Envoie les images de `content/sources/`, construit les briques, les télécharge et écrit
`trace.json` dans `--out`. Il faut boto3 et une session AWS.
"""

import argparse
import base64
import json
import os
import re
import subprocess
import sys
import time
from datetime import UTC, datetime
from pathlib import Path

from foundry.fleet import FLEET
from foundry.jobs import Job, Jobs
from foundry.learn import learn
from orchestrator import core, events

BUCKET = "foundry-bricks-vinsl"
REGION = "eu-west-3"


def parse_report(log: str) -> dict[str, float]:
    """Durées de la ligne REPORT que Lambda ajoute à la fin du journal."""
    fields = {"duration_ms": "Duration", "billed_ms": "Billed Duration", "init_ms": "Init Duration"}
    report = log[log.rfind("REPORT ") :]
    found = {}
    for name, label in fields.items():
        match = re.search(rf"(?:^|\t){label}: ([\d.]+) ms", report)
        found[name] = float(match[1]) if match else 0.0
    return found


def main() -> None:
    import boto3
    from botocore.config import Config

    parser = argparse.ArgumentParser(prog="orchestrator")
    parser.add_argument("--jobs", default="examples/portfolio.json")
    parser.add_argument("--content", type=Path, default=Path("content"))
    parser.add_argument("--out", type=Path, default=Path("build/run"))
    parser.add_argument("--traces", type=Path, default=Path("content/traces"))
    args = parser.parse_args()

    traces = [json.loads(p.read_text(encoding="utf-8")) for p in sorted(args.traces.glob("*.json"))]
    jobs, fleet = learn(Jobs.from_json(args.jobs), FLEET, traces)
    print("vitesses :", {w.category: round(w.pace, 2) for w in fleet}, f"({len(traces)} traces)")
    # 15 min d'attente et aucune relance cachée : les relances sont comptées par l'orchestrateur
    config = Config(read_timeout=910, retries={"total_max_attempts": 1}, max_pool_connections=16)
    lambdas = boto3.client("lambda", region_name=REGION, config=config)
    s3 = boto3.client("s3", region_name=REGION)

    for chapter in sorted({job.chapter for job in jobs.jobs}):
        for path in events.source_files(args.content, chapter):
            s3.upload_file(str(path), BUCKET, f"sources/{chapter}/{path.name}")

    now = datetime.now(UTC)
    run_id = now.strftime("%Y-%m-%dT%H-%M-%SZ")

    def invoke(job: Job, category: str, keys: dict[str, str]) -> core.Result:
        event = events.build_event(job, run_id, args.content, keys)
        began = time.monotonic()
        try:
            response = lambdas.invoke(
                FunctionName=f"foundry-{category.lower()}",
                Payload=json.dumps(event).encode(),
                LogType="Tail",
            )
            payload = json.load(response["Payload"])
        except Exception as error:  # réseau, quota : une tentative ratée comme une autre
            elapsed = (time.monotonic() - began) * 1000
            return core.Result(duration_ms=elapsed, error=str(error))
        report = parse_report(base64.b64decode(response["LogResult"]).decode("utf-8", "replace"))
        if "FunctionError" in response:
            return core.Result(**report, error=str(payload.get("errorMessage", payload))[:500])
        return core.Result(key=payload["key"], **report)

    started = time.monotonic()
    records = core.run(jobs, fleet, invoke, lambda: time.monotonic() - started)

    repository = os.environ.get("GITHUB_REPOSITORY")
    github_run = os.environ.get("GITHUB_RUN_ID")  # absent hors d'Actions (codespace compris)
    ci_url = (
        f"https://github.com/{repository}/actions/runs/{github_run}"
        if repository and github_run
        else ""
    )
    commit = subprocess.run(
        ["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, check=True
    ).stdout.strip()
    trace = core.trace(
        jobs,
        fleet,
        records,
        run_id=run_id,
        commit=commit,
        ci_url=ci_url,
        started_at=now.strftime("%Y-%m-%dT%H:%M:%SZ"),
    )
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "trace.json").write_text(json.dumps(trace, indent=2), encoding="utf-8")

    prefix = f"bricks/{run_id}/"
    for page in s3.get_paginator("list_objects_v2").paginate(Bucket=BUCKET, Prefix=prefix):
        for item in page.get("Contents", []):
            target = args.out / item["Key"]
            target.parent.mkdir(parents=True, exist_ok=True)
            s3.download_file(BUCKET, item["Key"], str(target))

    print(json.dumps(trace["totals"]))
    if not core.succeeded(jobs, records):
        sys.exit("Construction incomplète")


if __name__ == "__main__":
    main()
