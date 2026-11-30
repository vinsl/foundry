import pytest

from foundry.jobs import Job, Jobs

job_list_test1 = []
for i in range(1, 3):
    job = Job(id=str(i), type=f"type{i}", chapter=str(i), work=i, min_memory="S", deps=[])
    job_list_test1.append(job)
job_list_test1.append(Job(id="3", type="type3", chapter="3", work=3, min_memory="L", deps=["4"]))

job_list_test2 = []
for i in range(1, 3):
    job = Job(id=str(i), type=f"type{i}", chapter=str(i), work=i, min_memory="S", deps=[])
    job_list_test2.append(job)
job_list_test2.append(Job(id="1", type="type3", chapter="3", work=3, min_memory="L", deps=[]))

job_list_test3 = []
job_list_test3.append(Job(id="1", type="type1", chapter="1", work=1, min_memory="S", deps=["2"]))
job_list_test3.append(Job(id="2", type="type2", chapter="2", work=2, min_memory="M", deps=["1"]))


def test_unknown_dependency():
    with pytest.raises(ValueError, match="Unknown"):
        Jobs(job_list_test1)


def test_duplicate_jobs():
    with pytest.raises(ValueError, match="Duplicate"):
        Jobs(job_list_test2)


def test_load_portfolio():
    jobs = Jobs.from_json("examples/portfolio.json")
    assert len(jobs.jobs) == 36


def test_circular_dependency():
    with pytest.raises(ValueError, match="Cycle detected in job dependencies"):
        Jobs(job_list_test3)


def test_topological_sort():
    jobs = Jobs.from_json("examples/portfolio.json")
    sorted_jobs = jobs.topological_sort()
    seen_ids = set()
    for job in sorted_jobs:
        for dep in job.deps:
            assert dep in seen_ids, f"Job {job.id} has unsatisfied dependency {dep}"
        seen_ids.add(job.id)


def test_upward_rank():
    jobs = Jobs.from_json("examples/portfolio.json")
    upward_rank = jobs.upward_rank()
    assert upward_rank["repo-stats-robot"] == 2100
    assert upward_rank["diagram-robot"] == 1100
    assert upward_rank["thumbnail-robot"] == 3600
    assert upward_rank["chapter-scene-robot"] == 600
    assert upward_rank["chapter-robot"] == 400
