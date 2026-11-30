"""CLI et Gantt (écrit par Claude)."""

from foundry.__main__ import main
from foundry.gantt import render
from foundry.jobs import Job
from foundry.workers import Placement, Schedule, WorkerType


def test_render_marks_each_task_start_and_idle_time():
    worker = WorkerType(category="S", pace=1.0, price=1.0, max_concurrency=1, cold_start_time=0)
    job = Job(id="1", type="diagram", chapter="c", work=4, min_memory="S", deps=[])
    schedule = Schedule([Placement(job, worker, 0, 4, "S_0"), Placement(job, worker, 6, 10, "S_0")])

    assert render(schedule, width=10) == "S_0  |Aaaa..Aaaa|\nA=diagram"


def test_render_empty_schedule():
    assert render(Schedule()) == "(planning vide)"


def test_plan_command(capsys):
    main(["plan", "examples/portfolio.json"])
    output = capsys.readouterr().out
    assert "36 tâches" in output
    assert "gain de temps" in output
