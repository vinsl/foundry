"""Point d'entrée unique des Lambdas S/M/L : aiguille selon `event["type"]` (écrit par Claude)."""

import importlib

MODULES = {
    "repo-stats": "repo_stats",
    "diagram": "diagram",
    "cv-pdf": "cv_pdf",
    "thumbnail": "thumbnail",
    "chapter-scene": "chapter_scene",
    "chapter": "chapter",
    "manifest": "manifest",
    "scene-catalog": "scene_catalog",
    "scene-assets": "scene_assets",
}


def handler(event: dict, context: object) -> dict:
    module = MODULES.get(event["type"])
    if module is None:
        raise ValueError(f"Type de tâche inconnu : {event['type']}")
    return importlib.import_module(f"workers.{module}").handler(event, context)
