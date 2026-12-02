"""Vitesses apprises des traces précédentes (écrit par Claude)."""

from dataclasses import replace
from statistics import median

from foundry.jobs import Job, Jobs
from foundry.workers import WorkerType

REFERENCE = "M"  # sa vitesse vaut 1 par définition


def learn(jobs: Jobs, fleet: list[WorkerType], traces: list[dict]) -> tuple[Jobs, list[WorkerType]]:
    """Calibre la flotte puis les tâches sur des `trace.json` (docs/trace-schema.md).

    Durée d'une mesure : (end_s - start_s) × 1000, en ms. Les tâches `failed` sont ignorées.
    La catégorie d'un worker est le début de son nom (`M_2` -> `M`).

    1. Vitesse d'un type : pour chaque tâche mesurée à la fois sur REFERENCE et sur ce type,
       ratio = médiane des durées sur REFERENCE / médiane des durées sur le type.
       La vitesse est la médiane de ces ratios. Sans tâche commune : vitesse inchangée.
    2. Travail d'une tâche : médiane de (durée × vitesse apprise du type utilisé), arrondie,
       au moins 1. Tâche jamais mesurée : travail inchangé.

    Renvoie de nouveaux objets, sans modifier `jobs` ni `fleet`.
    """
    # tâche -> catégorie -> durées mesurées (ms)
    measures: dict[str, dict[str, list[float]]] = {}
    for trace in traces:
        for item in trace["jobs"]:
            if item["status"] != "failed":
                category = item["worker"].split("_")[0]
                duration = (item["end_s"] - item["start_s"]) * 1000
                measures.setdefault(item["id"], {}).setdefault(category, []).append(duration)

    paces = {}
    for worker in fleet:
        ratios = [
            median(by_type[REFERENCE]) / median(by_type[worker.category])
            for by_type in measures.values()
            if REFERENCE in by_type and median(by_type.get(worker.category, [0])) > 0
        ]
        pace = median(ratios) if ratios else 0
        paces[worker.category] = pace if pace > 0 and worker.category != REFERENCE else worker.pace

    def work(job: Job) -> int:
        samples = [
            duration * paces[category]
            for category, durations in measures.get(job.id, {}).items()
            if category in paces
            for duration in durations
        ]
        return max(1, round(median(samples))) if samples else job.work

    return (
        Jobs([replace(job, work=work(job)) for job in jobs.jobs]),
        [replace(worker, pace=paces[worker.category]) for worker in fleet],
    )
