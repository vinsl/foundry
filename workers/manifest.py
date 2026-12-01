"""Ouvrier `manifest` : manifeste final de la construction (exercice AWS Lambda de Vincent).

Entrée (event) :
    {"run_id": "2026-12-03T10-12-44Z", "id": "manifest",
     "expected": ["bricks/2026-12-03T10-12-44Z/repo-stats-robot.json", ...]}

Variable d'environnement :
    BRICKS_BUCKET       bucket S3 des briques

À faire :
    1. Lister toutes les clés sous `bricks/{run_id}/` avec list_objects_v2. Une réponse est
       paginée : tant que `IsTruncated`, rappeler avec `ContinuationToken`.
    2. Ignorer la clé du manifeste lui-même, `bricks/{run_id}/manifest.json` (relance possible).
    3. Si une clé de `expected` manque : lever ValueError en la nommant, sans rien écrire.
    4. Pour chaque brique, dans l'ordre des clés : get_object, puis SHA-256 (hexadécimal) et
       taille en octets de son contenu.
    5. Écrire le manifeste (type `application/json`) à la clé du point 2 :
       {"run_id": ..., "files": [{"key": ..., "sha256": ..., "size": ...}, ...]}
    6. Retourner {"id": ..., "key": ...}.
"""

import hashlib
import json
import os

from workers import aws


def handler(event: dict, context: object) -> dict:
    run_id = event["run_id"]
    bucket = os.environ["BRICKS_BUCKET"]
    prefix = f"bricks/{run_id}/"
    s3 = aws.client("s3")
    keys = []
    token = None
    while True:
        kwargs = {"Bucket": bucket, "Prefix": prefix}
        if token:
            kwargs["ContinuationToken"] = token
        page = s3.list_objects_v2(**kwargs)
        keys += [o["Key"] for o in page.get("Contents", []) if o["Key"] != f"{prefix}manifest.json"]
        if not page["IsTruncated"]:
            break
        token = page["NextContinuationToken"]
    if set(event["expected"]) - set(keys):
        missing_key = (set(event["expected"]) - set(keys)).pop()
        raise ValueError(f"Missing expected key: {missing_key}")
    files = []
    for key in sorted(keys):
        obj = s3.get_object(Bucket=bucket, Key=key)
        content = obj["Body"].read()
        sha256 = hashlib.sha256(content).hexdigest()
        size = len(content)
        files.append({"key": key, "sha256": sha256, "size": size})
    s3.put_object(
        Bucket=bucket,
        Key=f"{prefix}manifest.json",
        Body=json.dumps({"run_id": run_id, "files": files}),
        ContentType="application/json",
    )
    return {"id": event["id"], "key": f"{prefix}manifest.json"}
