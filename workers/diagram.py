"""Ouvrier `diagram` : schéma SVG d'un chapitre (exercice AWS Lambda de Vincent).

Entrée (event) :
    {"run_id": "2026-12-03T10-12-44Z", "id": "diagram-robot",
     "dot": "digraph { camera -> yolo -> moteurs }"}

Variable d'environnement :
    BRICKS_BUCKET       bucket S3 des briques

À faire :
    1. Lancer `dot -Tsvg` avec subprocess.run : source sur l'entrée standard, SVG récupéré sur la
       sortie standard (sans fichier temporaire ni shell), délai de 10 s.
    2. Si `dot` échoue (code de retour non nul) : lever ValueError contenant son message
       d'erreur, sans rien écrire.
    3. Écrire la brique avec aws.client("s3"), clé `bricks/{run_id}/{id}.svg`, type
       `image/svg+xml`.
    4. Retourner {"id": ..., "key": ...}.
"""

import os
import subprocess

from workers import aws


def handler(event: dict, context: object) -> dict:
    run_id = event["run_id"]
    id = event["id"]
    dot = subprocess.run(
        ["dot", "-Tsvg"],
        input=event["dot"].encode("utf-8"),
        capture_output=True,
        timeout=10,
    )
    if dot.returncode != 0:
        raise ValueError(dot.stderr.decode("utf-8"))
    aws.client("s3").put_object(
        Bucket=os.environ["BRICKS_BUCKET"],
        Key=f"bricks/{run_id}/{id}.svg",
        Body=dot.stdout,
        ContentType="image/svg+xml",
    )
    return {"id": id, "key": f"bricks/{run_id}/{id}.svg"}
