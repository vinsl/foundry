from dataclasses import dataclass, field

from foundry.jobs import MEMORY, Job, Jobs

MAX_DURATION_MS = 15 * 60 * 1000  # limite d'une invocation Lambda


@dataclass
class WorkerType:
    category: str
    pace: float
    price: float
    max_concurrency: int
    cold_start_time: int


@dataclass
class Placement:
    job: Job
    worker_type: WorkerType
    begin: float
    end: float
    worker_id: str


@dataclass
class Schedule:
    placements: list[Placement] = field(default_factory=list)

    def add_placement(self, placement: Placement):
        self.placements.append(placement)

    def makespan(self) -> float:
        if not self.placements:
            return 0.0
        return max(placement.end for placement in self.placements)

    def schedule_maker(self, jobs: Jobs, WorkerTypes: list[WorkerType]) -> "Schedule":
        self.placements = []  # chaque appel repart d'un planning vide
        workertypes_end_dict = {
            f"{wt.category}_{i}": 0 for wt in WorkerTypes for i in range(wt.max_concurrency)
        }
        jobs_end_dict = {job.id: 0 for job in jobs.order}
        for job in jobs.order:
            possible_begins = []
            for workertype in WorkerTypes:
                fits_memory = MEMORY[workertype.category] >= MEMORY[job.min_memory]
                fits_time = job.work / workertype.pace <= MAX_DURATION_MS
                if fits_memory and fits_time:
                    for i in range(workertype.max_concurrency):
                        worker_id = f"{workertype.category}_{i}"
                        is_cold = workertypes_end_dict[worker_id] == 0
                        cold_start = workertype.cold_start_time * is_cold
                        deps_wait = max([jobs_end_dict[dep] for dep in job.deps], default=0)
                        begin = max(workertypes_end_dict[worker_id], deps_wait) + cold_start
                        end = begin + (job.work / workertype.pace)
                        possible_begins.append((begin, workertype, end, worker_id))
            if len(possible_begins) == 0:
                raise ValueError(f"No suitable worker type found for job {job.id}")
            begin, workertype, end, worker_id = min(possible_begins, key=lambda x: x[0])
            placement = Placement(
                job=job,
                worker_type=workertype,
                begin=begin,
                end=end,
                worker_id=worker_id,
            )
            self.add_placement(placement)
            workertypes_end_dict[worker_id] = end
            jobs_end_dict[job.id] = end
        return self

    def heft_schedule_maker(
        self, jobs: Jobs, WorkerTypes: list[WorkerType], lambda_ratio: float = 0
    ) -> "Schedule":
        upward_rank = jobs.upward_rank()
        sorted_jobs = sorted(jobs.order, key=lambda job: upward_rank[job.id], reverse=True)
        self.placements = []  # chaque appel repart d'un planning vide
        workertypes_end_dict = {
            f"{wt.category}_{i}": 0 for wt in WorkerTypes for i in range(wt.max_concurrency)
        }
        jobs_end_dict = {job.id: 0 for job in sorted_jobs}
        for job in sorted_jobs:
            possible_ends = []
            for workertype in WorkerTypes:
                fits_memory = MEMORY[workertype.category] >= MEMORY[job.min_memory]
                fits_time = job.work / workertype.pace <= MAX_DURATION_MS
                if fits_memory and fits_time:
                    for i in range(workertype.max_concurrency):
                        worker_id = f"{workertype.category}_{i}"
                        is_cold = workertypes_end_dict[worker_id] == 0
                        cold_start = workertype.cold_start_time * is_cold
                        deps_wait = max([jobs_end_dict[dep] for dep in job.deps], default=0)
                        begin = max(workertypes_end_dict[worker_id], deps_wait) + cold_start
                        end = begin + (job.work / workertype.pace)
                        possible_ends.append((begin, workertype, end, worker_id))
            if len(possible_ends) == 0:
                raise ValueError(f"No suitable worker type found for job {job.id}")
            begin, workertype, end, worker_id = min(
                possible_ends, key=lambda x: x[2] + lambda_ratio * x[1].price * (x[2] - x[0])
            )
            placement = Placement(
                job=job,
                worker_type=workertype,
                begin=begin,
                end=end,
                worker_id=worker_id,
            )
            self.add_placement(placement)
            workertypes_end_dict[worker_id] = end
            jobs_end_dict[job.id] = end
        return self

    def replan(
        self,
        jobs: Jobs,
        WorkerTypes: list[WorkerType],
        kept: list[Placement],
        now: float,
        down: dict[str, float] | None = None,
        lambda_ratio: float = 0,
    ) -> "Schedule":
        """Replanifie après une panne (exercice de Vincent).

        kept : placements conservés tels quels (tâches finies ou en cours sur un worker sain).
        now  : instant de la replanification ; aucune nouvelle tâche ne commence avant.
        down : worker_id en panne -> instant où il redevient disponible (il redémarre à froid).

        Toutes les tâches absentes de `kept` (y compris celle qui a échoué) sont replacées
        avec la règle HEFT. Le planning obtenu contient `kept` et les nouveaux placements.
        """
        self.placements = kept.copy()  # chaque appel repart d'un planning vide
        workertypes_end_dict = {
            f"{wt.category}_{i}": 0 for wt in WorkerTypes for i in range(wt.max_concurrency)
        }
        jobs_end_dict = {}
        warm = set()  # instances déjà démarrées
        for placement in kept:
            worker_id = placement.worker_id
            workertypes_end_dict[worker_id] = max(workertypes_end_dict[worker_id], placement.end)
            jobs_end_dict[placement.job.id] = placement.end
            warm.add(worker_id)
        for worker_id, available_at in (down or {}).items():
            workertypes_end_dict[worker_id] = available_at
            warm.discard(worker_id)  # redémarrage à froid
        upward_rank = jobs.upward_rank()
        for job in sorted(jobs.order, key=lambda job: upward_rank[job.id], reverse=True):
            if job.id in jobs_end_dict:
                continue  # tâche déjà planifiée dans `kept`
            possible_ends = []
            for workertype in WorkerTypes:
                fits_memory = MEMORY[workertype.category] >= MEMORY[job.min_memory]
                fits_time = job.work / workertype.pace <= MAX_DURATION_MS
                if fits_memory and fits_time:
                    for i in range(workertype.max_concurrency):
                        worker_id = f"{workertype.category}_{i}"
                        is_cold = worker_id not in warm
                        cold_start = workertype.cold_start_time * is_cold
                        deps_wait = max([jobs_end_dict[dep] for dep in job.deps], default=0)
                        begin = max(workertypes_end_dict[worker_id], deps_wait, now) + cold_start
                        end = begin + (job.work / workertype.pace)
                        possible_ends.append((begin, workertype, end, worker_id))
            if len(possible_ends) == 0:
                raise ValueError(f"No suitable worker type found for job {job.id}")
            begin, workertype, end, worker_id = min(
                possible_ends, key=lambda x: x[2] + lambda_ratio * x[1].price * (x[2] - x[0])
            )
            placement = Placement(
                job=job,
                worker_type=workertype,
                begin=begin,
                end=end,
                worker_id=worker_id,
            )
            self.add_placement(placement)
            workertypes_end_dict[worker_id] = end
            jobs_end_dict[job.id] = end
            warm.add(worker_id)
        return self
