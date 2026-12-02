"""Replanification sur panne (tests par Claude, code par Vincent)."""

from foundry.jobs import Job, Jobs
from foundry.workers import Placement, Schedule, WorkerType

ONE = [WorkerType(category="S", pace=1.0, price=0.5, max_concurrency=1, cold_start_time=10)]
TWO = [WorkerType(category="S", pace=1.0, price=0.5, max_concurrency=2, cold_start_time=10)]


def job(id, work, deps=()):
    return Job(id=id, type="t", chapter="c", work=work, min_memory="S", deps=deps)


def kept(j, begin, end, worker_id="S_0", types=ONE):
    return Placement(job=j, worker_type=types[0], begin=begin, end=end, worker_id=worker_id)


def by_id(schedule):
    return {p.job.id: p for p in schedule.placements}


def test_kept_placements_are_unchanged_and_the_rest_starts_after_now():
    a, b = job("a", 100), job("b", 50)
    done = kept(a, 10, 110)
    result = by_id(Schedule().replan(Jobs([a, b]), ONE, [done], now=200))
    assert result["a"] == done
    assert (result["b"].begin, result["b"].end) == (200, 250)  # instance chaude


def test_running_job_keeps_its_worker_busy_and_its_successor_waiting():
    a, b = job("a", 100), job("b", 50, ["a"])
    running = kept(a, 10, 110, types=TWO)
    result = by_id(Schedule().replan(Jobs([a, b]), TWO, [running], now=40))
    assert result["b"].begin >= 110


def test_down_worker_restarts_cold():
    a = job("a", 100)
    result = by_id(Schedule().replan(Jobs([a]), ONE, [], now=50, down={"S_0": 300}))
    assert (result["a"].begin, result["a"].end) == (310, 410)


def test_healthy_worker_is_preferred_to_the_down_one():
    a = job("a", 100)
    result = by_id(Schedule().replan(Jobs([a]), TWO, [], now=50, down={"S_0": 300}))
    assert result["a"].worker_id == "S_1"
    assert result["a"].begin == 60


def test_every_job_is_placed_once_with_dependencies_respected():
    a, b, c, d = job("a", 100), job("b", 300, ["a"]), job("c", 50, ["a"]), job("d", 10, ["b", "c"])
    schedule = Schedule().replan(Jobs([a, b, c, d]), TWO, [kept(a, 10, 110, types=TWO)], now=120)
    assert sorted(p.job.id for p in schedule.placements) == ["a", "b", "c", "d"]
    result = by_id(schedule)
    assert min(result[i].begin for i in "bcd") >= 120
    assert result["d"].begin >= max(result["b"].end, result["c"].end)


def test_used_worker_that_failed_restarts_cold():
    a, b = job("a", 100), job("b", 50)
    result = by_id(Schedule().replan(Jobs([a, b]), ONE, [kept(a, 10, 110)], 120, {"S_0": 300}))
    assert result["b"].begin == 310


def test_longest_remaining_path_is_placed_first():
    short, long, tail = job("short", 10), job("long", 20), job("tail", 500, ["long"])
    result = by_id(Schedule().replan(Jobs([short, long, tail]), ONE, [], now=0))
    assert result["long"].begin < result["short"].begin
