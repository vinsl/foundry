"""Ouvrier `scene-assets` : éléments SVG d'un décor, en perspective isométrique (écrit par Claude).

Entrée : {"run_id", "id": "scene-assets-labo"} ; le décor est la fin de l'identifiant.
Les couleurs d'accent viennent de la variable CSS `--accent`, fixée par le site.
Première version sobre : le dessin est retravaillé en phase 7.
"""

from workers import bricks

ACCENT = "var(--accent,#6B7280)"


def _box(x: float, y: float, w: float, d: float, h: float, top: str = "#cbd5e1") -> str:
    """Pavé isométrique posé en (x, y) : face gauche, face droite, dessus."""
    dx, dy = 0.866, 0.5

    def point(i: float, j: float, k: float) -> str:
        return f"{x + (i - j) * dx:.1f},{y + (i + j) * dy - k:.1f}"

    faces = (
        ([(0, d, 0), (w, d, 0), (w, d, h), (0, d, h)], "#64748b"),
        ([(w, 0, 0), (w, d, 0), (w, d, h), (w, 0, h)], "#475569"),
        ([(0, 0, h), (w, 0, h), (w, d, h), (0, d, h)], top),
    )
    return "".join(
        f'<polygon points="{" ".join(point(*p) for p in points)}" fill="{fill}"/>'
        for points, fill in faces
    )


def _serveurs() -> str:
    return "".join(
        _box(110 + i * 70, 120 + i * 40, 50, 40, 150)
        + "".join(_box(122 + i * 70, 60 + i * 40 + j * 24, 26, 4, 6, ACCENT) for j in range(4))
        for i in range(4)
    )


def _labo() -> str:
    return (
        _box(200, 150, 220, 90, 60)
        + _box(200, 100, 60, 40, 40, ACCENT)
        + _box(290, 160, 40, 30, 20)
    )


def _data() -> str:
    heights = (40, 70, 55, 100, 130, 160)
    return "".join(
        _box(110 + i * 50, 140 + i * 29, 36, 36, h, ACCENT) for i, h in enumerate(heights)
    )


def _atelier() -> str:
    return (
        _box(200, 170, 200, 90, 50)
        + _box(190, 120, 24, 24, 90, ACCENT)
        + _box(190, 40, 110, 20, 20, ACCENT)
    )


def _default() -> str:
    return (
        _box(220, 150, 180, 90, 55) + _box(210, 100, 70, 8, 50, ACCENT) + _box(330, 190, 30, 30, 70)
    )


DECORS = {
    "serveurs": _serveurs,
    "labo": _labo,
    "data": _data,
    "atelier": _atelier,
    "default": _default,
}


def render(decor: str) -> str:
    if decor not in DECORS:
        raise ValueError(f"Décor inconnu : {decor}")
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 520 420">{DECORS[decor]()}</svg>'


def handler(event: dict, context: object) -> dict:
    svg = render(event["id"].removeprefix("scene-assets-"))
    key = bricks.write(event, f"{event['id']}.svg", svg, "image/svg+xml")
    return {"id": event["id"], "key": key}
