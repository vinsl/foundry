"""Valide l'exercice `repo-stats`, sans réseau ni AWS (écrit par Claude)."""

import io
import json
import urllib.request

import pytest

from workers import aws, repo_stats

pytestmark = pytest.mark.xfail(raises=NotImplementedError, reason="exercice à écrire")

EVENT = {"run_id": "run-1", "id": "repo-stats-robot", "repo": "owner/name"}
RESPONSES = {
    "https://api.github.com/repos/owner/name": {"stargazers_count": 3, "pushed_at": "2025-06-30"},
    "https://api.github.com/repos/owner/name/languages": {"Python": 1200},
}


class FakeSSM:
    def get_parameter(self, Name, WithDecryption=False):
        assert Name == "/test/token"
        assert WithDecryption, "un SecureString doit être déchiffré"
        return {"Parameter": {"Value": "jeton-test"}}


class FakeS3:
    def __init__(self):
        self.puts = []

    def put_object(self, **kwargs):
        self.puts.append(kwargs)


@pytest.fixture
def s3(monkeypatch):
    fake_s3 = FakeS3()
    monkeypatch.setenv("GITHUB_TOKEN_PARAM", "/test/token")
    monkeypatch.setenv("BRICKS_BUCKET", "test-bucket")
    monkeypatch.setattr(aws, "client", {"ssm": FakeSSM(), "s3": fake_s3}.__getitem__)

    def fake_urlopen(request, timeout=None):
        assert request.get_header("Authorization") == "Bearer jeton-test"
        assert timeout == 10
        return io.BytesIO(json.dumps(RESPONSES[request.full_url]).encode())

    monkeypatch.setattr(urllib.request, "urlopen", fake_urlopen)
    return fake_s3


def test_writes_brick_to_s3(s3):
    repo_stats.handler(EVENT, None)

    (put,) = s3.puts
    assert put["Bucket"] == "test-bucket"
    assert put["Key"] == "bricks/run-1/repo-stats-robot.json"
    assert put["ContentType"] == "application/json"
    assert json.loads(put["Body"]) == {
        "id": "repo-stats-robot",
        "repo": "owner/name",
        "stars": 3,
        "pushed_at": "2025-06-30",
        "languages": {"Python": 1200},
    }


def test_returns_brick_location(s3):
    result = repo_stats.handler(EVENT, None)

    assert result == {"id": "repo-stats-robot", "key": "bricks/run-1/repo-stats-robot.json"}
