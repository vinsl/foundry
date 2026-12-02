"""Ouvrier `scene-catalog` : valide et publie `scenes.json` (écrit par Claude).

Entrée : {"run_id", "id"}. Les données sont dans `workers/data/scenes.json`.
"""

import json
import re
from pathlib import Path

from workers import bricks

DATA = Path(__file__).parent / "data" / "scenes.json"


def load() -> dict:
    data = json.loads(DATA.read_text(encoding="utf-8"))
    names = [company["name"].casefold() for company in data["companies"]]
    if len(set(names)) != len(names):
        raise ValueError("Entreprise en double dans le catalogue")
    for company in data["companies"]:
        if not re.fullmatch(r"#[0-9A-F]{6}", company["color"]):
            raise ValueError(f"Couleur invalide : {company['name']}")
    return data


def handler(event: dict, context: object) -> dict:
    return bricks.write_json(event, load(), "scenes.json")
