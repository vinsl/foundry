"""Orchestrateur, sans AWS (écrit par Claude)."""

import itertools
from pathlib import Path

from foundry.__main__ import FLEET
from foundry.jobs import Job, Jobs
from orchestrator import core
from orchestrator.__main__ import parse_report
from orchestrator.events import build_event

JOBS = Jobs.from_json("examples/portfolio.json")


def build(failures: dict[str, int] | None = None):
    left = dict(failures or {})
    ticks = itertools.count()
    calls = []

    def invoke(job: Job, category: str, keys: dict[str, str]) -> core.Result:
        assert all(dep in keys for dep in job.deps)
        calls.append(job.id)
        if left.get(job.id, 0):
            left[job.id] -= 1
            return core.Result(duration_ms=10, billed_ms=10, error="panne")
        return core.Result(key=f"k/{job.id}", duration_ms=100, billed_ms=101, init_ms=5)

    records = core.run(JOBS, FLEET, invoke, lambda: next(ticks) / 10)
    return records, calls


def trace_of(records):
    return core.trace(JOBS, FLEET, records, run_id="r", commit="c", ci_url="", started_at="s")


def test_every_job_runs_once():
    records, calls = build()
    assert sorted(calls) == sorted(job.id for job in JOBS.jobs)
    assert core.succeeded(JOBS, records)
    result = trace_of(records)
    assert {job["status"] for job in result["jobs"]} == {"ok"}
    assert {job["worker"] for job in result["jobs"]} <= {w["id"] for w in result["workers"]}
    assert result["totals"]["naive_makespan_s"] > 0


def test_failed_job_is_retried():
    records, calls = build({"diagram-robot": 2})
    assert calls.count("diagram-robot") == 3
    assert core.succeeded(JOBS, records)
    job = next(j for j in trace_of(records)["jobs"] if j["id"] == "diagram-robot")
    assert (job["status"], job["attempts"]) == ("retried", 3)


def test_third_failure_stops_the_build():
    records, calls = build({"diagram-robot": 3})
    assert calls.count("diagram-robot") == 3
    assert "manifest" not in calls
    assert not core.succeeded(JOBS, records)
    assert "naive_makespan_s" not in trace_of(records)["totals"]


def test_every_job_has_its_event():
    keys = {job.id: f"k/{job.id}" for job in JOBS.jobs}
    for job in JOBS.jobs:
        event = build_event(job, "r", Path("content"), keys)
        assert (event["id"], event["type"]) == (job.id, job.type)


def test_report_line_is_parsed():
    log = (
        "REPORT RequestId: x\tDuration: 12.50 ms\tBilled Duration: 913 ms\t"
        "Memory Size: 512 MB\tInit Duration: 900.10 ms\t\n"
    )
    assert parse_report(log) == {"duration_ms": 12.5, "billed_ms": 913.0, "init_ms": 900.1}
