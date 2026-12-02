"""Ouvrier `chapter` : assemble les briques d'un chapitre (écrit par Claude).

Entrée : {"run_id", "id", "chapter", "inputs": [clés des briques]}
Les briques JSON sont incluses, les autres sont référencées par leur clé.
"""

import hashlib
import json

from workers import bricks


def handler(event: dict, context: object) -> dict:
    parts = []
    for key in sorted(event["inputs"]):
        body = bricks.read(key)
        part = {"key": key, "sha256": hashlib.sha256(body).hexdigest()}
        if key.endswith(".json"):
            part["data"] = json.loads(body)
        parts.append(part)
    return bricks.write_json(event, {"chapter": event["chapter"], "parts": parts})
