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


def test_unknown_dependency():
    with pytest.raises(ValueError, match="Unknown"):
        Jobs(job_list_test1)


def test_duplicate_jobs():
    with pytest.raises(ValueError, match="Duplicate"):
        Jobs(job_list_test2)


def test_load_portfolio():
    jobs = Jobs.from_json("examples/portfolio.json")
    assert len(jobs.jobs) == 36
