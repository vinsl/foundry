"""Ouvrier `cv-pdf` : compile `cv/cv.tex` en PDF public (écrit par Claude).

Entrée : {"run_id", "id"}. La source est copiée dans l'image Lambda (voir Dockerfile).
pdfLaTeX est requis : la compatibilité ATS du CV dépend de ses primitives.
"""

import os
import re
import subprocess
import tempfile
from pathlib import Path

from workers import bricks

SOURCE = Path(__file__).parent.parent / "cv" / "cv.tex"
# numéro français ou international : le PDF est public, il n'en contient aucun
PHONE = re.compile(r"(\+\d{2}|\b0)[ .~-]?[1-9]([ .~-]?\d{2}){4}|tel:")


def handler(event: dict, context: object) -> dict:
    if PHONE.search(SOURCE.read_text(encoding="utf-8")):
        raise ValueError("Numéro de téléphone dans le CV : PDF public refusé")
    with tempfile.TemporaryDirectory() as build:
        run = subprocess.run(
            ["pdflatex", "-interaction=nonstopmode", "-halt-on-error", "-no-shell-escape",
             f"-output-directory={build}", str(SOURCE)],
            # dans Lambda, seul /tmp est accessible en écriture
            env=os.environ | {"HOME": build, "TEXMFVAR": build},
            capture_output=True,
            timeout=120,
        )  # fmt: skip
        if run.returncode != 0:
            raise ValueError(run.stdout.decode("utf-8", "replace")[-2000:])
        pdf = (Path(build) / "cv.pdf").read_bytes()
    key = bricks.write(event, "cv.pdf", pdf, "application/pdf")
    return {"id": event["id"], "key": key}
