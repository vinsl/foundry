"""Entrée de chaque ouvrier, à partir de `content/` (écrit par Claude)."""

import json
from pathlib import Path

from foundry.jobs import Job

IMAGE_SUFFIXES = {".jpg", ".jpeg", ".png", ".webp"}


def source_files(content: Path, chapter: str) -> list[Path]:
    folder = content / "sources" / chapter
    return sorted(p for p in folder.glob("*") if p.suffix.lower() in IMAGE_SUFFIXES)


def build_event(job: Job, run_id: str, content: Path, keys: dict[str, str]) -> dict:
    """`keys` : identifiant d'une tâche terminée -> clé S3 de sa brique."""
    event = {"run_id": run_id, "id": job.id, "type": job.type}
    inputs = [keys[dep] for dep in job.deps]
    chapter = job.chapter
    if job.type == "repo-stats":
        repos = json.loads((content / "repos.json").read_text(encoding="utf-8"))
        event["repo"] = repos[chapter]
    elif job.type == "diagram":
        event["dot"] = (content / "diagrams" / f"{chapter}.dot").read_text(encoding="utf-8")
    elif job.type == "thumbnail":
        event["sources"] = [f"sources/{chapter}/{p.name}" for p in source_files(content, chapter)]
    elif job.type == "chapter-scene":
        scene = (content / "scenes" / f"{chapter}.json").read_text(encoding="utf-8")
        event |= {"chapter": chapter, "scene": json.loads(scene), "inputs": inputs}
    elif job.type == "chapter":
        event |= {"chapter": chapter, "inputs": inputs}
    elif job.type == "manifest":
        event["expected"] = sorted(keys.values())
    return event
