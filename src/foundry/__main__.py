"""CLI : `python -m foundry plan <jobs.json>` (écrit par Claude)."""

import argparse
import json
from pathlib import Path

from foundry.fleet import FLEET, USD_PER_GB_SECOND
from foundry.gantt import render
from foundry.jobs import Jobs
from foundry.learn import learn
from foundry.workers import Schedule


def cost_usd(schedule: Schedule) -> float:
    """Coût des durées d'exécution, démarrage à froid exclu."""
    gb_ms = sum(p.worker_type.price * (p.end - p.begin) for p in schedule.placements)
    return gb_ms / 1000 * USD_PER_GB_SECOND


def plan(path: str, lambda_ratio: float, trace_paths: list[str] | None = None) -> str:
    jobs, fleet, source = Jobs.from_json(path), FLEET, "vitesses provisoires"
    if trace_paths:
        traces = [json.loads(Path(p).read_text(encoding="utf-8")) for p in trace_paths]
        jobs, fleet = learn(jobs, fleet, traces)
        source = f"vitesses apprises de {len(traces)} trace(s)"
    naive = Schedule().schedule_maker(jobs, fleet)
    heft = Schedule().heft_schedule_maker(jobs, fleet, lambda_ratio=lambda_ratio)
    gain = 1 - heft.makespan() / naive.makespan() if naive.makespan() else 0.0
    return "\n".join(
        [
            f"{len(jobs.jobs)} tâches · simulation, {source}",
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
    plan_parser.add_argument("--traces", nargs="+", help="trace.json de constructions réelles")
    args = parser.parse_args(argv)
    print(plan(args.jobs, args.lambda_ratio, args.traces))


if __name__ == "__main__":
    main()
