"""Valide l'exercice `diagram` avec le vrai Graphviz, sans AWS (écrit par Claude)."""

import pytest

from workers import aws, diagram

EVENT = {"run_id": "run-1", "id": "diagram-robot", "dot": "digraph { camera -> yolo }"}


class FakeS3:
    def __init__(self):
        self.puts = []

    def put_object(self, **kwargs):
        self.puts.append(kwargs)


@pytest.fixture
def s3(monkeypatch):
    fake_s3 = FakeS3()
    monkeypatch.setenv("BRICKS_BUCKET", "test-bucket")
    monkeypatch.setattr(aws, "client", {"s3": fake_s3}.__getitem__)
    return fake_s3


def test_writes_svg_brick(s3):
    result = diagram.handler(EVENT, None)

    assert result == {"id": "diagram-robot", "key": "bricks/run-1/diagram-robot.svg"}
    (put,) = s3.puts
    assert put["Bucket"] == "test-bucket"
    assert put["Key"] == "bricks/run-1/diagram-robot.svg"
    assert put["ContentType"] == "image/svg+xml"
    body = put["Body"].decode() if isinstance(put["Body"], bytes) else put["Body"]
    assert "<svg" in body
    assert "camera" in body and "yolo" in body


def test_invalid_dot_raises_and_writes_nothing(s3):
    with pytest.raises(ValueError, match="syntax error"):
        diagram.handler(EVENT | {"dot": "digraph {"}, None)

    assert s3.puts == []
