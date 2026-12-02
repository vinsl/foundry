"""Suit le plan HEFT, mesure, relance et replanifie, puis produit `trace.json` (écrit par Claude).

L'invocation et l'horloge sont injectées : tout se teste sans AWS.
Le worker `M_2` est un emplacement logique : AWS choisit seul l'instance physique.
"""

from collections.abc import Callable
from concurrent.futures import FIRST_COMPLETED, ThreadPoolExecutor, wait
from dataclasses import dataclass

from foundry.fleet import USD_PER_GB_SECOND
from foundry.jobs import MEMORY, Job, Jobs
from foundry.workers import Placement, Schedule, WorkerType

MAX_RETRIES = 2


@dataclass
class Result:
    key: str | None = None  # brique produite ; None = échec
    duration_ms: float = 0
    billed_ms: float = 0
    init_ms: float = 0
    error: str = ""


@dataclass
class Record:
    job: Job
    worker_type: WorkerType
    worker_id: str
    attempts: int = 0
    billed_ms_by_memory: float = 0  # somme (Go × ms facturées) de toutes les tentatives
    result: Result | None = None
    start_s: float = 0
    end_s: float = 0


def run(
    jobs: Jobs,
    fleet: list[WorkerType],
    invoke: Callable[[Job, str, dict[str, str]], Result],
    clock: Callable[[], float],
) -> list[Record]:
    """`invoke(job, catégorie, clés produites)` ; `clock()` : secondes depuis le début."""
    pending = {p.job.id: p for p in Schedule().heft_schedule_maker(jobs, fleet).placements}
    records: dict[str, Record] = {}
    done: dict[str, Placement] = {}
    keys: dict[str, str] = {}
    running = {}  # future -> (placement, instant du lancement)
    stopped = False

    with ThreadPoolExecutor(max_workers=sum(w.max_concurrency for w in fleet)) as pool:
        while pending or running:
            busy = {p.worker_id for p, _ in running.values()}
            for placement in sorted(pending.values(), key=lambda p: p.begin):
                job, worker_id = placement.job, placement.worker_id
                if stopped or worker_id in busy:
                    continue
                busy.add(worker_id)  # la tête de file réserve son worker, même si elle attend
                if all(dep in keys for dep in job.deps):
                    del pending[job.id]
                    future = pool.submit(invoke, job, placement.worker_type.category, dict(keys))
                    running[future] = (placement, clock())
            if not running:
                break

            finished, _ = wait(running, return_when=FIRST_COMPLETED)
            failed = False
            for future in finished:
                placement, launched = running.pop(future)
                job, result = placement.job, future.result()
                end = clock()
                record = records.get(job.id) or Record(job, placement.worker_type, "")
                records[job.id] = record
                record.worker_type, record.worker_id = placement.worker_type, placement.worker_id
                record.attempts += 1
                record.result = result
                record.billed_ms_by_memory += result.billed_ms * placement.worker_type.price
                record.end_s = end
                record.start_s = max(launched, end - result.duration_ms / 1000)
                if result.key is None:
                    failed = True
                    stopped = stopped or record.attempts > MAX_RETRIES
                    print(f"échec {job.id} (tentative {record.attempts}) : {result.error}")
                else:
                    keys[job.id] = result.key
                    done[job.id] = Placement(
                        job, placement.worker_type, record.start_s * 1000, end * 1000,
                        placement.worker_id,
                    )  # fmt: skip

            if failed and not stopped:
                now = clock() * 1000
                kept = list(done.values())
                for p, launched in running.values():
                    expected = launched * 1000 + p.job.work / p.worker_type.pace
                    kept.append(
                        Placement(
                            p.job,
                            p.worker_type,
                            launched * 1000,
                            max(now, expected),
                            p.worker_id,
                        )
                    )
                plan = Schedule().replan(jobs, fleet, kept, now)
                kept_ids = {p.job.id for p in kept}
                pending = {p.job.id: p for p in plan.placements if p.job.id not in kept_ids}
    return list(records.values())


def succeeded(jobs: Jobs, records: list[Record]) -> bool:
    return len(records) == len(jobs.jobs) and all(r.result.key for r in records)


def _naive(jobs: Jobs, fleet: list[WorkerType], records: list[Record]) -> tuple[float, float]:
    """Plan naïf calculé sur les durées mesurées : (durée en s, coût en $)."""
    work = {r.job.id: r.result.duration_ms * r.worker_type.pace for r in records}
    inits = [r.result.init_ms for r in records if r.result.init_ms]
    cold = sum(inits) / len(inits) if inits else 0
    measured = Jobs(
        [
            Job(j.id, j.type, j.chapter, work[j.id], j.min_memory, j.deps)
            for j in jobs.jobs  # même ordre que le plan d'origine
        ]
    )
    fleet = [WorkerType(w.category, w.pace, w.price, w.max_concurrency, cold) for w in fleet]
    schedule = Schedule().schedule_maker(measured, fleet)
    billed = sum(p.worker_type.price * (p.end - p.begin) for p in schedule.placements)
    first = {p.worker_id: p.worker_type.price for p in schedule.placements}
    billed += sum(first.values()) * cold  # l'initialisation d'une image est facturée
    return schedule.makespan() / 1000, billed / 1000 * USD_PER_GB_SECOND


def trace(
    jobs: Jobs,
    fleet: list[WorkerType],
    records: list[Record],
    *,
    run_id: str,
    commit: str,
    ci_url: str,
    started_at: str,
) -> dict:
    """Format : docs/trace-schema.md. Les totaux naïfs n'existent que si tout a réussi."""
    cost = sum(r.billed_ms_by_memory for r in records) / 1000 * USD_PER_GB_SECOND
    totals = {
        "makespan_s": round(max((r.end_s for r in records), default=0), 3),
        "cost_usd": round(cost, 8),
    }
    if succeeded(jobs, records):
        naive_s, naive_cost = _naive(jobs, fleet, records)
        totals |= {
            "naive_makespan_s": round(naive_s, 3),
            "naive_cost_usd": round(naive_cost, 8),
        }
    workers = sorted({(r.worker_id, r.worker_type.category) for r in records})
    return {
        "schema_version": 1,
        "run_id": run_id,
        "commit": commit,
        "ci_url": ci_url,
        "started_at": started_at,
        "workers": [{"id": i, "type": t, "memory_mb": MEMORY[t]} for i, t in workers],
        "jobs": [
            {
                "id": r.job.id,
                "chapter": r.job.chapter,
                "type": r.job.type,
                "deps": list(r.job.deps),
                "worker": r.worker_id,
                "cold_start_s": round(r.result.init_ms / 1000, 3),
                "start_s": round(r.start_s, 3),
                "end_s": round(r.end_s, 3),
                "status": "failed" if not r.result.key else "retried" if r.attempts > 1 else "ok",
                "attempts": r.attempts,
            }
            for r in sorted(records, key=lambda r: r.start_s)
        ],
        "totals": totals,
    }
