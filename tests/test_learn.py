"""Vitesses apprises (écrit par Claude)."""

import pytest

from foundry.jobs import Job, Jobs
from foundry.learn import learn
from foundry.workers import WorkerType


def make_jobs() -> Jobs:
    return Jobs(
        [
            Job("a", "t", "c", 1000, "S", ()),
            Job("b", "t", "c", 1000, "S", ("a",)),
            Job("jamais", "t", "c", 700, "S", ()),
        ]
    )


def make_fleet() -> list[WorkerType]:
    return [WorkerType(c, p, 1.0, 3, 500) for c, p in (("S", 0.3), ("M", 1.0), ("L", 0.9))]


def trace(*measures: tuple[str, str, float], status: str = "ok") -> dict:
    return {
        "jobs": [
            {"id": job, "worker": worker, "start_s": 2.0, "end_s": 2.0 + s, "status": status}
            for job, worker, s in measures
        ]
    }


def test_pace_and_work():
    traces = [
        trace(("a", "M_0", 0.2), ("b", "S_1", 1.2)),
        trace(("a", "S_0", 0.8), ("b", "M_2", 0.3)),
    ]
    jobs, fleet = make_jobs(), make_fleet()
    learned_jobs, learned_fleet = learn(jobs, fleet, traces)
    paces = {w.category: w.pace for w in learned_fleet}
    # ratios de S : a = 200/800, b = 300/1200 -> 0,25 ; L jamais mesuré
    assert paces == pytest.approx({"S": 0.25, "M": 1.0, "L": 0.9})
    works = {j.id: j.work for j in learned_jobs.jobs}
    assert works == {"a": 200, "b": 300, "jamais": 700}
    assert [j.deps for j in learned_jobs.jobs] == [j.deps for j in jobs.jobs]
    assert fleet[0].pace == 0.3 and jobs.jobs[0].work == 1000


def test_median_ignores_outlier():
    traces = [trace(("a", "M_0", s)) for s in (0.1, 0.12, 5.0)]
    learned_jobs, _ = learn(make_jobs(), make_fleet(), traces)
    assert learned_jobs.jobs[0].work == 120


def test_failed_ignored_and_work_at_least_one():
    traces = [trace(("a", "M_0", 9.0), status="failed"), trace(("b", "M_0", 0.0))]
    learned_jobs, _ = learn(make_jobs(), make_fleet(), traces)
    assert [j.work for j in learned_jobs.jobs] == [1000, 1, 700]


def test_no_trace_changes_nothing():
    jobs, fleet = make_jobs(), make_fleet()
    learned_jobs, learned_fleet = learn(jobs, fleet, [])
    assert learned_jobs.jobs == jobs.jobs
    assert learned_fleet == fleet
