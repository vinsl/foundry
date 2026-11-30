"""Gantt ASCII d'un planning (écrit par Claude)."""

from string import ascii_uppercase

from foundry.jobs import MEMORY
from foundry.workers import Schedule


def render(schedule: Schedule, width: int = 80) -> str:
    """Une ligne par instance : majuscule au début d'une tâche, minuscules ensuite, '.' au repos.

    Une tâche plus courte qu'une colonne peut être recouverte par la suivante.
    """
    if not schedule.placements:
        return "(planning vide)"
    scale = width / schedule.makespan()
    types = dict.fromkeys(p.job.type for p in schedule.placements)
    letters = dict(zip(types, ascii_uppercase, strict=False))

    rows: dict[tuple[int, str], list[str]] = {}
    for p in sorted(schedule.placements, key=lambda p: p.begin):
        key = (MEMORY[p.worker_type.category], p.worker_id)
        row = rows.setdefault(key, ["."] * width)
        first = min(int(p.begin * scale), width - 1)
        last = max(first + 1, int(p.end * scale))
        letter = letters[p.job.type]
        row[first:last] = letter + letter.lower() * (last - first - 1)

    lines = [f"{worker_id:<5}|{''.join(row)}|" for (_, worker_id), row in sorted(rows.items())]
    legend = "  ".join(f"{letter}={job_type}" for job_type, letter in letters.items())
    return "\n".join([*lines, legend])
