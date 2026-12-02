"""Ouvrier `thumbnail` : images d'un chapitre en plusieurs tailles (écrit par Claude).

Entrée : {"run_id", "id", "sources": ["sources/robot/labo.jpg", ...]}
Sortie : une image WebP par source et par largeur, et l'index `{id}.json`.
Les métadonnées EXIF (dont la position GPS) ne sont pas recopiées.
"""

import io
from pathlib import PurePosixPath

from workers import bricks

WIDTHS = (320, 640, 1280)


def handler(event: dict, context: object) -> dict:
    from PIL import Image, ImageOps  # fourni par l'image Lambda

    images = []
    for source in event["sources"]:
        with Image.open(io.BytesIO(bricks.read(source))) as opened:
            picture = ImageOps.exif_transpose(opened).convert("RGB")
        # jamais d'agrandissement : une petite source donne moins de tailles
        for width in sorted({min(w, picture.width) for w in WIDTHS}):
            height = max(1, round(picture.height * width / picture.width))
            out = io.BytesIO()
            picture.resize((width, height), Image.Resampling.LANCZOS).save(
                out, "WEBP", quality=82, method=6
            )
            name = f"{event['id']}-{PurePosixPath(source).stem}-{width}.webp"
            key = bricks.write(event, name, out.getvalue(), "image/webp")
            images.append({"source": source, "key": key, "width": width, "height": height})
    return bricks.write_json(event, {"id": event["id"], "images": images})
