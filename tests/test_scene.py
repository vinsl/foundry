"""Scène du recruteur (écrit par Claude)."""

import json
from pathlib import Path

import pytest
from hypothesis import given
from hypothesis import strategies as st

from foundry.fleet import FLEET
from foundry.scene import RESTART_MS, clean, company_for, decor_for, scene_jobs, simulate

CATALOG = json.loads(Path("workers/data/scenes.json").read_text(encoding="utf-8"))
ARGS = ("Thales", "Ingénieur Cloud", "plateforme", FLEET)


@pytest.mark.parametrize(
    "role,decor",
    [
        ("Ingénieur DevOps", "serveurs"),
        ("Développeur embarqué", "labo"),
        ("ML Engineer", "data"),
        ("Roboticien", "atelier"),
        ("Ingénieur robotique", "atelier"),
        ("Email marketing", "default"),
    ],
)
def test_decor(role, decor):
    assert decor_for(role, "", CATALOG) == decor


def test_company_and_text():
    assert company_for("  thales ", CATALOG)["color"] == "#242A75"
    assert company_for("Inconnue", CATALOG)["color"] == CATALOG["default_color"]
    assert len(clean("a" * 100)) == 40
    assert len(scene_jobs("x" * 100, "", "")) == 7


@given(st.sampled_from(["S_0", "M_0", "L_0"]), st.floats(0, 5000))
def test_failure_keeps_dependencies(worker, at):
    result = simulate(*ARGS, fail_worker=worker, fail_at_ms=at)
    placed = {j["id"]: j for j in result["jobs"]}
    assert len(placed) == len(result["jobs"]) == 7
    for job in scene_jobs(*ARGS[:3]):
        for dep in job.deps:
            assert placed[dep]["end_ms"] <= placed[job.id]["start_ms"]
    for job in result["jobs"]:
        # sur l'ouvrier tombé, rien ne démarre pendant son redémarrage
        assert not (job["worker"] == worker and at < job["start_ms"] < at + RESTART_MS - 1)


def test_traces_calibrate_fleet():
    trace = {
        "jobs": [
            {"id": "x", "worker": "M_0", "status": "ok", "start_s": 0, "end_s": 1},
            {"id": "x", "worker": "S_0", "status": "ok", "start_s": 0, "end_s": 10},
        ]
    }
    assert simulate(*ARGS, traces=[trace])["planned_ms"] != simulate(*ARGS)["planned_ms"]
