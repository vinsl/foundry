"""Ouvrier `chapter-scene` : compose `scene.json` (écrit par Claude, format dans docs/scenes.md).

Entrée : {"run_id", "id", "chapter", "scene": {...description...}, "inputs": [clés des briques]}
"""

import json

from workers import bricks

SIZE = {"width": 1600, "height": 900}


def _element(kind: str, x: int, y: int, w: int, h: int, **data) -> dict:
    return {"kind": kind, "x": x, "y": y, "w": w, "h": h, **data}


def _read_json(key: str) -> dict:
    return json.loads(bricks.read(key))


def compose(description: dict, inputs: list[str]) -> list[dict]:
    posters = [{"src": k, "caption": "Architecture"} for k in inputs if k.endswith(".svg")]
    stats = []
    for key in inputs:
        if not key.endswith(".json"):
            continue
        brick = _read_json(key)
        for image in brick.get("images", []):
            # une affiche par source, dans sa plus grande taille (les largeurs sont croissantes)
            posters = [p for p in posters if p.get("source") != image["source"]]
            posters.append({"src": image["key"], "source": image["source"], "caption": ""})
        if "repo" in brick:
            total = sum(brick["languages"].values())
            top = sorted(brick["languages"].items(), key=lambda item: -item[1])[:3]
            stats += [{"label": name, "value": f"{size / total:.0%}"} for name, size in top]

    elements = [
        _element("sign", 80, 40, 560, 90, text=description["place"], period=description["period"]),
        _element("robot-vincent", 560, 560, 160, 240),
        _element("robot-colleague", 1240, 580, 150, 220),
        _element("robot-project", 820, 700, 200, 120, action=description.get("action", "")),
        _element("stack", 80, 780, 600, 80, items=description["stack"]),
        _element("worksite", 1420, 720, 140, 140),
    ]
    # trois affiches au plus : au-delà le mur devient illisible
    for i, poster in enumerate(posters[:3]):
        elements.append(
            _element(
                "poster",
                80 + i * 340,
                180,
                300,
                220,
                src=poster["src"],
                caption=poster["caption"],
            )
        )
    if stats:  # pas de données, pas de tableau
        elements.append(_element("board", 1120, 180, 400, 280, rows=stats))
    return elements


def handler(event: dict, context: object) -> dict:
    scene = {
        "schema_version": 1,
        "chapter": event["chapter"],
        "size": SIZE,
        "decor": event["scene"].get("decor", "default"),
        "elements": compose(event["scene"], event["inputs"]),
    }
    return bricks.write_json(event, scene)
