"""Valide l'exercice `manifest`, sans réseau ni AWS (écrit par Claude)."""

import hashlib
import io
import json

import pytest

from workers import aws, manifest

BRICKS = {
    "bricks/run-1/c.pdf": b"%PDF",
    "bricks/run-1/a.json": b'{"a": 1}',
    "bricks/run-1/b.svg": b"<svg/>",
}
MANIFEST_KEY = "bricks/run-1/manifest.json"
EVENT = {"run_id": "run-1", "id": "manifest", "expected": sorted(BRICKS)}


class FakeS3:
    """Pages de 2 clés, comme S3 pagine à 1 000."""

    def __init__(self, objects):
        self.objects = dict(objects)
        self.puts = []

    def list_objects_v2(self, Bucket, Prefix, ContinuationToken=None):
        assert Bucket == "test-bucket"
        keys = sorted(k for k in self.objects if k.startswith(Prefix))
        start = int(ContinuationToken or 0)
        page = {"Contents": [{"Key": k} for k in keys[start : start + 2]]}
        page["IsTruncated"] = start + 2 < len(keys)
        if page["IsTruncated"]:
            page["NextContinuationToken"] = str(start + 2)
        return page

    def get_object(self, Bucket, Key):
        assert Bucket == "test-bucket"
        return {"Body": io.BytesIO(self.objects[Key])}

    def put_object(self, **kwargs):
        self.puts.append(kwargs)


def use_s3(monkeypatch, objects):
    s3 = FakeS3(objects)
    monkeypatch.setenv("BRICKS_BUCKET", "test-bucket")
    monkeypatch.setattr(aws, "client", {"s3": s3}.__getitem__)
    return s3


def test_writes_manifest_of_all_pages(monkeypatch):
    # un autre run et un ancien manifeste ne doivent pas y figurer
    extra = {"bricks/run-2/z.json": b"{}", MANIFEST_KEY: b"ancien"}
    s3 = use_s3(monkeypatch, BRICKS | extra)

    result = manifest.handler(EVENT, None)

    assert result == {"id": "manifest", "key": MANIFEST_KEY}
    (put,) = s3.puts
    assert put["Bucket"] == "test-bucket"
    assert put["Key"] == MANIFEST_KEY
    assert put["ContentType"] == "application/json"
    assert json.loads(put["Body"]) == {
        "run_id": "run-1",
        "files": [
            {"key": key, "sha256": hashlib.sha256(body).hexdigest(), "size": len(body)}
            for key, body in sorted(BRICKS.items())
        ],
    }


def test_missing_brick_raises_and_writes_nothing(monkeypatch):
    s3 = use_s3(monkeypatch, {k: v for k, v in BRICKS.items() if k != "bricks/run-1/b.svg"})

    with pytest.raises(ValueError, match="b.svg"):
        manifest.handler(EVENT, None)

    assert s3.puts == []
