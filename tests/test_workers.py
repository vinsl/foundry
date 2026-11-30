from foundry.jobs import Job, Jobs
from foundry.workers import Schedule, WorkerType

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


def test_heft_schedule_maker_robot():
    jobs_robot = Jobs(robot_jobs)
    schedule = Schedule().heft_schedule_maker(jobs_robot, worker_types_robot)
    assert schedule.makespan() == 3300
