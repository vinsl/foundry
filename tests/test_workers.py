import pytest

from foundry.jobs import Job, Jobs
from foundry.workers import MAX_DURATION_MS, Schedule, WorkerType

job_list_test1 = []
for i in range(1, 3):
    job = Job(
        id=str(i), type=f"type{i}", chapter=str(i), work=500 + i * 100, min_memory="S", deps=[]
    )
    job_list_test1.append(job)
job_list_test1.append(Job(id="3", type="type3", chapter="3", work=200, min_memory="M", deps=["1"]))

Jobs_test1 = Jobs(job_list_test1)

worker_types_test1 = [
    WorkerType(
        category="S",
        pace=1.0,
        price=0.1,
        max_concurrency=1,
        cold_start_time=0,
    ),
    WorkerType(
        category="M",
        pace=1.0,
        price=0.2,
        max_concurrency=1,
        cold_start_time=0,
    ),
]


robot_jobs = [
    Job(
        id="repo-stats-robot",
        type="repo-stats",
        chapter="robot",
        work=1500,
        min_memory="S",
        deps=[],
    ),
    Job(id="diagram-robot", type="diagram", chapter="robot", work=500, min_memory="S", deps=[]),
    Job(
        id="thumbnail-robot", type="thumbnail", chapter="robot", work=3000, min_memory="M", deps=[]
    ),
    Job(
        id="chapter-scene-robot",
        type="chapter-scene",
        chapter="robot",
        work=200,
        min_memory="S",
        deps=["diagram-robot", "thumbnail-robot", "repo-stats-robot"],
    ),
    Job(
        id="chapter-robot",
        type="chapter",
        chapter="robot",
        work=100,
        min_memory="S",
        deps=["chapter-scene-robot"],
    ),
]

wid_jobs = [
    Job(
        id="1",
        type="1",
        chapter="1",
        work=1000,
        min_memory="S",
        deps=[],
    ),
    Job(
        id="2",
        type="1",
        chapter="1",
        work=800,
        min_memory="S",
        deps=[],
    ),
    Job(
        id="3",
        type="1",
        chapter="1",
        work=500,
        min_memory="S",
        deps=[],
    ),
]

lambda_job = [
    Job(
        id="1",
        type="1",
        chapter="1",
        work=1000,
        min_memory="S",
        deps=[],
    )
]

worker_types_robot = [
    WorkerType(
        category="S",
        pace=1.0,
        price=0.1,
        max_concurrency=1,
        cold_start_time=0,
    ),
    WorkerType(
        category="M",
        pace=1.0,
        price=0.2,
        max_concurrency=1,
        cold_start_time=0,
    ),
]

worker_types_wid = [
    WorkerType(
        category="S",
        pace=1.0,
        price=0.1,
        max_concurrency=2,
        cold_start_time=0,
    )
]

worker_types_lambda = [
    WorkerType(
        category="S",
        pace=1.0,
        price=1.0,
        max_concurrency=1,
        cold_start_time=0,
    ),
    WorkerType(
        category="M",
        pace=2.0,
        price=4.0,
        max_concurrency=1,
        cold_start_time=0,
    ),
]


def test_schedule_maker():
    schedule = Schedule().schedule_maker(Jobs_test1, worker_types_test1)
    assert len(schedule.placements) == 3
    assert schedule.placements[2].job.id == "3"


def test_schedule_maker_robot():
    jobs_robot = Jobs(robot_jobs)
    schedule = Schedule().schedule_maker(jobs_robot, worker_types_robot)
    assert len(schedule.placements) == 5
    assert schedule.makespan() == 3800
    for placement in schedule.placements:
        if placement.job.id == "chapter-scene-robot":
            assert placement.begin == 3500
            assert placement.end == 3700


def test_schedule_maker_wid():
    jobs_wid = Jobs(wid_jobs)
    schedule = Schedule().schedule_maker(jobs_wid, worker_types_wid)
    assert len(schedule.placements) == 3
    assert schedule.makespan() == 1300
    for placement in schedule.placements:
        if placement.job.id == "1":
            workerid1 = placement.worker_id
        elif placement.job.id == "2":
            workerid2 = placement.worker_id
    assert workerid1 != workerid2


def test_heft_schedule_maker_robot():
    jobs_robot = Jobs(robot_jobs)
    schedule = Schedule().heft_schedule_maker(jobs_robot, worker_types_robot, lambda_ratio=0)
    assert schedule.makespan() == 3300


def test_heft_schedule_maker_wid():
    jobs_wid = Jobs(wid_jobs)
    schedule = Schedule().heft_schedule_maker(jobs_wid, worker_types_wid, lambda_ratio=0)
    assert schedule.makespan() == 1300
    for placement in schedule.placements:
        if placement.job.id == "1":
            workerid1 = placement.worker_id
        elif placement.job.id == "2":
            workerid2 = placement.worker_id
        elif placement.job.id == "3":
            workerid3 = placement.worker_id
    assert workerid1 != workerid2 and workerid2 == workerid3


def test_heft_schedule_maker_lambda():
    jobs_lambda = Jobs(lambda_job)
    schedule_1 = Schedule().heft_schedule_maker(jobs_lambda, worker_types_lambda, lambda_ratio=1)
    schedule_0_2 = Schedule().heft_schedule_maker(
        jobs_lambda, worker_types_lambda, lambda_ratio=0.2
    )
    assert schedule_1.placements[0].worker_type.category == "S"
    assert schedule_0_2.placements[0].worker_type.category == "M"


# Tests ci-dessous écrits par Claude.
ALGORITHMS = [Schedule.schedule_maker, Schedule.heft_schedule_maker]


def one_job(work):
    return Jobs([Job(id="1", type="1", chapter="1", work=work, min_memory="S", deps=[])])


@pytest.mark.parametrize("algorithm", ALGORITHMS)
def test_too_long_on_slow_worker_goes_to_fast_one(algorithm):
    schedule = algorithm(Schedule(), one_job(MAX_DURATION_MS + 1), worker_types_lambda)
    assert schedule.placements[0].worker_type.category == "M"


@pytest.mark.parametrize("algorithm", ALGORITHMS)
def test_too_long_everywhere_is_rejected(algorithm):
    with pytest.raises(ValueError, match="No suitable worker"):
        algorithm(Schedule(), one_job(2 * MAX_DURATION_MS + 1), worker_types_lambda)


@pytest.mark.parametrize("algorithm", ALGORITHMS)
def test_second_call_replaces_the_plan(algorithm):
    schedule = Schedule()
    algorithm(schedule, one_job(100), worker_types_lambda)
    algorithm(schedule, one_job(100), worker_types_lambda)
    assert len(schedule.placements) == 1
