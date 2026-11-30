"""CLI : `python -m foundry plan <jobs.json>` (écrit par Claude)."""

import argparse

from foundry.gantt import render
from foundry.jobs import MEMORY, Jobs
from foundry.workers import Schedule, WorkerType

USD_PER_GB_SECOND = 0.0000166667

# Valeurs PROVISOIRES, à remplacer par les mesures (jour 5).
# `work` est en ms sur la référence M (1769 Mo = 1 vCPU) ; en dessous, la part de CPU est
# proportionnelle à la mémoire ; au-dessus, une tâche mono-thread ne va pas plus vite.
# `price` = mémoire en Go : le coût est proportionnel aux Go-secondes.
# Concurrence 3 : concurrence réservée par fonction (cahier des charges).
FLEET = [
    WorkerType(
        category=category,
        pace=min(1.0, memory / MEMORY["M"]),
        price=memory / 1024,
        max_concurrency=3,
        cold_start_time=500,
    )
    for category, memory in MEMORY.items()
]


def cost_usd(schedule: Schedule) -> float:
    """Coût des durées d'exécution, démarrage à froid exclu."""
    gb_ms = sum(p.worker_type.price * (p.end - p.begin) for p in schedule.placements)
    return gb_ms / 1000 * USD_PER_GB_SECOND


def plan(path: str, lambda_ratio: float) -> str:
    jobs = Jobs.from_json(path)
    naive = Schedule().schedule_maker(jobs, FLEET)
    heft = Schedule().heft_schedule_maker(jobs, FLEET, lambda_ratio=lambda_ratio)
    gain = 1 - heft.makespan() / naive.makespan() if naive.makespan() else 0.0
    return "\n".join(
        [
            f"{len(jobs.jobs)} tâches · simulation, vitesses provisoires",
            "",
            render(heft),
            "",
            f"naïf : {naive.makespan() / 1000:6.1f} s · {cost_usd(naive):.6f} $",
            f"HEFT : {heft.makespan() / 1000:6.1f} s · {cost_usd(heft):.6f} $",
            f"gain de temps : {gain:.0%}",
        ]
    )


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(prog="foundry")
    commands = parser.add_subparsers(dest="command", required=True)
    plan_parser = commands.add_parser("plan", help="planifie et affiche le Gantt")
    plan_parser.add_argument("jobs", help="fichier JSON des tâches")
    plan_parser.add_argument(
        "--lambda", dest="lambda_ratio", type=float, default=0.0, help="poids du coût (0 = temps)"
    )
    args = parser.parse_args(argv)
    print(plan(args.jobs, args.lambda_ratio))


if __name__ == "__main__":
    main()
