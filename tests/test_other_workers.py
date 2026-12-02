"""Ouvriers écrits par Claude et aiguilleur, sans réseau ni AWS."""

import hashlib
import io
import json
import subprocess
from pathlib import Path
from xml.etree import ElementTree

import pytest

from workers import aws, chapter, cv_pdf, dispatch, scene_assets, scene_catalog

PORTFOLIO = json.loads(Path("examples/portfolio.json").read_text(encoding="utf-8"))["jobs"]


class FakeS3:
    def __init__(self):
        self.objects = {}

    def get_object(self, Bucket, Key):
        return {"Body": io.BytesIO(self.objects[Key])}

    def put_object(self, Bucket, Key, Body, ContentType):
        self.objects[Key] = Body.encode() if isinstance(Body, str) else Body


@pytest.fixture
def s3(monkeypatch):
    fake = FakeS3()
    monkeypatch.setenv("BRICKS_BUCKET", "test-bucket")
    monkeypatch.setattr(aws, "client", {"s3": fake}.__getitem__)
    return fake


def run(kind, job_id, **event):
    return dispatch.handler({"type": kind, "run_id": "run-1", "id": job_id, **event}, None)


def read(s3, result):
    return json.loads(s3.objects[result["key"]])


def test_dispatch_covers_portfolio():
    assert {job["type"] for job in PORTFOLIO} <= set(dispatch.MODULES)
    with pytest.raises(ValueError, match="inconnu"):
        run("autre", "x")


def test_thumbnail_resizes_without_upscaling_or_exif(s3):
    image = pytest.importorskip("PIL.Image")
    source = image.new("RGB", (800, 400), "red")
    exif = image.Exif()
    exif[0x010F] = "appareil"
    out = io.BytesIO()
    source.save(out, "JPEG", exif=exif)
    s3.objects["sources/robot/labo.jpg"] = out.getvalue()

    result = run("thumbnail", "thumbnail-robot", sources=["sources/robot/labo.jpg"])

    images = read(s3, result)["images"]
    assert [(i["width"], i["height"]) for i in images] == [(320, 160), (640, 320), (800, 400)]
    with image.open(io.BytesIO(s3.objects[images[0]["key"]])) as small:
        assert small.format == "WEBP"
        assert not small.getexif()


def test_chapter_scene_uses_real_inputs(s3):
    s3.objects["bricks/run-1/diagram-robot.svg"] = b"<svg/>"
    s3.objects["bricks/run-1/repo-stats-robot.json"] = json.dumps(
        {"repo": "o/n", "languages": {"C++": 300, "Python": 100}}
    ).encode()
    description = {"place": "Labo", "period": "2025", "stack": ["Linux"], "decor": "labo"}

    result = run(
        "chapter-scene",
        "chapter-scene-robot",
        chapter="robot",
        scene=description,
        inputs=list(s3.objects),
    )

    scene = read(s3, result)
    elements = {e["kind"]: e for e in scene["elements"]}
    assert elements["poster"]["src"] == "bricks/run-1/diagram-robot.svg"
    assert elements["board"]["rows"][0] == {"label": "C++", "value": "75%"}
    for e in scene["elements"]:
        assert e["x"] >= 0 and e["x"] + e["w"] <= scene["size"]["width"]
        assert e["y"] >= 0 and e["y"] + e["h"] <= scene["size"]["height"]


def test_chapter_scene_without_stats_has_no_board(s3):
    description = {"place": "Labo", "period": "2024", "stack": []}
    result = run("chapter-scene", "s", chapter="capteur", scene=description, inputs=[])

    assert "board" not in [e["kind"] for e in read(s3, result)["elements"]]


def test_chapter_assembles_parts(s3):
    s3.objects = {"b.svg": b"<svg/>", "a.json": b'{"n": 1}'}

    result = chapter.handler(
        {"run_id": "run-1", "id": "chapter-robot", "chapter": "robot", "inputs": list(s3.objects)},
        None,
    )

    first, second = read(s3, result)["parts"]
    assert first["data"] == {"n": 1}
    assert second == {"key": "b.svg", "sha256": hashlib.sha256(b"<svg/>").hexdigest()}


def test_catalog_is_valid_and_matches_decors(s3):
    result = run("scene-catalog", "scene-catalog")

    assert result["key"] == "bricks/run-1/scenes.json"
    data = read(s3, result)
    assert len(data["companies"]) >= 100
    assert {r["decor"] for r in data["roles"]} | {data["default_decor"]} == set(scene_assets.DECORS)
    assert data == scene_catalog.load()


@pytest.mark.parametrize("decor", scene_assets.DECORS)
def test_scene_assets_are_well_formed_svg(s3, decor):
    result = run("scene-assets", f"scene-assets-{decor}")

    root = ElementTree.fromstring(s3.objects[result["key"]])
    assert len(root) > 0


def fake_pdflatex(command, **kwargs):
    build = next(a for a in command if a.startswith("-output-directory=")).split("=", 1)[1]
    Path(build, "cv.pdf").write_bytes(b"%PDF")
    return subprocess.CompletedProcess(command, 0)


def test_cv_pdf_writes_pdf(s3, monkeypatch):
    # la vraie compilation se vérifie dans l'image : TeX n'est pas installé ici
    monkeypatch.setattr(subprocess, "run", fake_pdflatex)

    result = run("cv-pdf", "cv-pdf")

    assert s3.objects[result["key"]] == b"%PDF"


@pytest.mark.parametrize("phone", ["06 12 34 56 78", "+33~6~12~34~56~78", "+41 7 91 23 45 67"])
def test_cv_pdf_refuses_phone_number(s3, monkeypatch, tmp_path, phone):
    source = tmp_path / "cv.tex"
    source.write_text(phone, encoding="utf-8")
    monkeypatch.setattr(cv_pdf, "SOURCE", source)

    with pytest.raises(ValueError, match="téléphone"):
        run("cv-pdf", "cv-pdf")

    assert s3.objects == {}
