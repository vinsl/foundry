import json
from collections import deque
from dataclasses import dataclass

MEMORY = {"S": 512, "M": 1769, "L": 3008}


@dataclass(frozen=True)
class Job:
    id: str
    type: str
    chapter: str
    work: int
    min_memory: str
    deps: tuple[str, ...]

    def __post_init__(self):
        object.__setattr__(self, "deps", tuple(self.deps))

    @property
    def memory(self) -> int:
        return MEMORY[self.min_memory]


class Jobs:
    degrees: dict[str, int]
    successors: dict[str, list[str]]
    order: list[Job]

    def __init__(self, jobs: list[Job]):
        self.jobs = jobs

        if find_duplicates := self.find_duplicates():
            raise ValueError(f"Duplicate jobs found: {find_duplicates}")
        if unknown_deps := self.unknown_dependencies():
            raise ValueError(f"Unknown dependencies found: {unknown_deps}")

        self.degrees = {job.id: 0 for job in self.jobs}
        self.successors = {job.id: [] for job in self.jobs}
        for job in self.jobs:
            for dep in job.deps:
                self.successors[dep].append(job.id)
                self.degrees[job.id] += 1
        self.order = self.topological_sort()

    @classmethod
    def from_json(cls, json_file: str) -> "Jobs":
        with open(json_file) as f:
            data = json.load(f)
        jobs = [Job(**job) for job in data["jobs"]]
        return cls(jobs)

    def find_duplicates(self):
        seen, duplicates = set(), []
        for job in self.jobs:
            if job.id in seen:
                duplicates.append(job.id)
            else:
                seen.add(job.id)
        return duplicates

    def unknown_dependencies(self):
        all_job_ids = {job.id for job in self.jobs}
        unknown_deps = {}
        for job in self.jobs:
            for dep in job.deps:
                if dep not in all_job_ids:
                    if job.id not in unknown_deps:
                        unknown_deps[job.id] = []
                    unknown_deps[job.id].append(dep)
        return unknown_deps

    def topological_sort(self) -> list[Job]:
        sorted_jobs = []
        degrees = self.degrees.copy()
        zero_degree_queue = deque([job.id for job in self.jobs if degrees[job.id] == 0])
        dict_job_by_id = {job.id: job for job in self.jobs}
        while zero_degree_queue:
            current_id = zero_degree_queue.popleft()
            current_job = dict_job_by_id[current_id]
            sorted_jobs.append(current_job)
            for successor in self.successors[current_id]:
                degrees[successor] -= 1
                if degrees[successor] == 0:
                    zero_degree_queue.append(successor)
        if len(sorted_jobs) != len(self.jobs):
            raise ValueError("Cycle detected in job dependencies")
        return sorted_jobs

    def upward_rank(self) -> dict[str, int]:
        upward_rank = {job.id: 0 for job in self.jobs}
        for job in reversed(self.order):
            max_successor_eft = max(
                (upward_rank[successor] for successor in self.successors[job.id]), default=0
            )
            upward_rank[job.id] = job.work + max_successor_eft
        return upward_rank
