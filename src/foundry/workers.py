from dataclasses import dataclass, field

from foundry.jobs import Job


@dataclass
class WorkerType:
    category: str
    capacity: int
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
