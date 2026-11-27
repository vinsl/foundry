import json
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
    def __init__(self, jobs: list[Job]):
        self.jobs = jobs
        if find_duplicates := self.find_duplicates():
            raise ValueError(f"Duplicate jobs found: {find_duplicates}")
        if unknown_deps := self.unknown_dependencies():
            raise ValueError(f"Unknown dependencies found: {unknown_deps}")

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
