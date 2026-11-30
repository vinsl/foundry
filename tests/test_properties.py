"""Invariants de tout planning, vérifiés sur des DAG aléatoires (écrit par Claude)."""

from itertools import pairwise

import pytest
from hypothesis import given
from hypothesis import strategies as st

from foundry.jobs import MEMORY, Job, Jobs
from foundry.workers import Schedule, WorkerType

CATEGORIES = list(MEMORY)


@st.composite
def dags(draw) -> Jobs:
    """Une tâche ne dépend que de tâches d'indice inférieur : aucun cycle possible."""
    size = draw(st.integers(min_value=1, max_value=15))
    jobs = []
    for i in range(size):
        deps = draw(st.sets(st.integers(0, i - 1))) if i else set()
        jobs.append(
            Job(
                id=str(i),
                type="t",
                chapter="c",
                work=draw(st.integers(1, 5000)),
                min_memory=draw(st.sampled_from(CATEGORIES)),
                deps=[str(d) for d in sorted(deps)],
            )
        )
    # L'ordre de la liste ne doit pas être déjà un ordre topologique.
    return Jobs(draw(st.permutations(jobs)))


@st.composite
def fleets(draw) -> list[WorkerType]:
    """Un type L est toujours présent, pour que chaque tâche ait un worker compatible."""
    categories = draw(st.sets(st.sampled_from(CATEGORIES))) | {"L"}
    return [
        WorkerType(
            category=category,
            pace=draw(st.floats(0.5, 4.0)),
            price=draw(st.floats(0.1, 10.0)),
            max_concurrency=draw(st.integers(1, 3)),
            cold_start_time=draw(st.integers(0, 500)),
        )
        for category in sorted(categories)
    ]


def naive(jobs: Jobs, fleet: list[WorkerType]) -> Schedule:
    return Schedule().schedule_maker(jobs, fleet)


def heft(jobs: Jobs, fleet: list[WorkerType]) -> Schedule:
    return Schedule().heft_schedule_maker(jobs, fleet)


def heft_cost(jobs: Jobs, fleet: list[WorkerType]) -> Schedule:
    return Schedule().heft_schedule_maker(jobs, fleet, lambda_ratio=1.0)


@pytest.mark.parametrize("algorithm", [naive, heft, heft_cost])
@given(jobs=dags(), fleet=fleets())
def test_schedule_invariants(algorithm, jobs, fleet):
    schedule = algorithm(jobs, fleet)
    placements = {p.job.id: p for p in schedule.placements}

    # Chaque tâche est placée exactement une fois.
    assert len(schedule.placements) == len(jobs.jobs)
    assert placements.keys() == {job.id for job in jobs.jobs}

    by_worker: dict[str, list] = {}
    for p in schedule.placements:
        # Dépendances : pas de début avant la fin de chaque parent.
        for dep in p.job.deps:
            assert p.begin >= placements[dep].end
        # Mémoire.
        assert MEMORY[p.worker_type.category] >= p.job.memory
        # Durée cohérente avec la vitesse du worker.
        assert p.end - p.begin == pytest.approx(p.job.work / p.worker_type.pace)
        by_worker.setdefault(p.worker_id, []).append(p)

    for worker_placements in by_worker.values():
        ordered = sorted(worker_placements, key=lambda p: p.begin)
        # Démarrage à froid avant la première tâche d'une instance.
        assert ordered[0].begin >= ordered[0].worker_type.cold_start_time
        # Pas de chevauchement sur une même instance.
        for previous, current in pairwise(ordered):
            assert current.begin >= previous.end
