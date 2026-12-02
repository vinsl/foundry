"""Lecture et écriture des briques dans S3, communes aux ouvriers (écrit par Claude)."""

import json
import os

from workers import aws


def read(key: str) -> bytes:
    return aws.client("s3").get_object(Bucket=os.environ["BRICKS_BUCKET"], Key=key)["Body"].read()


def write(event: dict, name: str, body: bytes | str, content_type: str) -> str:
    key = f"bricks/{event['run_id']}/{name}"
    aws.client("s3").put_object(
        Bucket=os.environ["BRICKS_BUCKET"], Key=key, Body=body, ContentType=content_type
    )
    return key


def write_json(event: dict, data: dict, name: str | None = None) -> dict:
    """Écrit la brique JSON principale d'une tâche et renvoie la réponse du handler."""
    body = json.dumps(data, ensure_ascii=False)
    key = write(event, name or f"{event['id']}.json", body, "application/json")
    return {"id": event["id"], "key": key}
