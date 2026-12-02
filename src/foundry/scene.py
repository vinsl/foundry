"""La scène du recruteur, simulée dans le navigateur avec le même ordonnanceur (écrit par Claude).

Aucun accès réseau ni fichier : ce module tourne tel quel dans Pyodide.
"""

import re
import unicodedata
from dataclasses import replace

from foundry.jobs import Job, Jobs
from foundry.learn import learn
from foundry.workers import Placement, Schedule, WorkerType

MAX_TEXT = 40
RESTART_MS = 3000  # un ouvrier tombé redémarre après ce délai, comme un pod

# (suffixe, type, travail estimé en ms sur M, mémoire minimale, dépendances)
STEPS = [
    ("decor", "scene-assets", 900, "M", ()),
    ("enseigne", "sign", 300, "S", ()),
    ("robot", "robot", 700, "S", ()),
    ("equipe", "team", 600, "S", ()),
    ("affiche", "diagram", 500, "S", ()),
    ("legende", "caption", 200, "S", ("enseigne", "robot")),
    ("assemblage", "chapter-scene", 400, "S", ("decor", "equipe", "affiche", "legende")),
]


def clean(text: str) -> str:
    """Texte saisi par le visiteur : une ligne, 40 caractères au plus (affiché en texte brut)."""
    return " ".join(str(text).split())[:MAX_TEXT].strip()


def _fold(text: str) -> str:
    decomposed = unicodedata.normalize("NFKD", text.casefold())
    return "".join(c for c in decomposed if not unicodedata.combining(c))


def decor_for(role: str, project: str, catalog: dict) -> str:
    """Premier décor dont un mot-clé est un mot (ou un début de mot long) du poste ou du projet."""
    for text in (_fold(role), _fold(project)):
        for rule in catalog["roles"]:
            for keyword in map(_fold, rule["keywords"]):
                end = r"\b" if len(keyword) <= 3 else ""
                if re.search(rf"\b{re.escape(keyword)}{end}", text):
                    return rule["decor"]
    return catalog["default_decor"]


def company_for(name: str, catalog: dict) -> dict:
    """Entreprise du catalogue, sinon couleur neutre et nom saisi."""
    wanted = _fold(clean(name))
    for company in catalog["companies"]:
        if _fold(company["name"]) == wanted:
            return dict(company)
    return {"name": clean(name), "color": catalog["default_color"], "sector": ""}


def scene_jobs(company: str, role: str, project: str) -> list[Job]:
    """Tâches de construction d'une scène. Un texte plus long demande plus de travail."""
    lengths = {
        "enseigne": len(clean(company)),
        "robot": len(clean(role)),
        "affiche": len(clean(project)),
    }
    return [
        Job(
            id=name,
            type=kind,
            chapter="scene",
            work=work + 10 * lengths.get(name, 0),
            min_memory=memory,
            deps=deps,
        )
        for name, kind, work, memory, deps in STEPS
    ]


def _as_dict(placement: Placement) -> dict:
    return {
        "id": placement.job.id,
        "worker": placement.worker_id,
        "type": placement.worker_type.category,
        "start_ms": round(placement.begin),
        "end_ms": round(placement.end),
    }


def simulate(
    company: str,
    role: str,
    project: str,
    fleet: list[WorkerType],
    traces: list[dict] | None = None,
    fail_worker: str | None = None,
    fail_at_ms: float = 0,
    lambda_ratio: float = 0,
) -> dict:
    """Plan HEFT et plan naïf de la scène, avec panne facultative d'un ouvrier.

    Les vitesses des types viennent des `traces` réelles ; le travail des tâches de la scène
    reste une estimation. En cas de panne à `fail_at_ms`, la tâche en cours sur `fail_worker`
    est perdue, les autres tâches commencées sont gardées et le reste est replanifié.
    """
    jobs = Jobs(scene_jobs(company, role, project))
    if traces:
        _, fleet = learn(jobs, fleet, traces)
    # la scène est petite : une instance par type, pour qu'on voie les ouvriers travailler
    fleet = [replace(worker, max_concurrency=1) for worker in fleet]
    heft = Schedule().heft_schedule_maker(jobs, fleet, lambda_ratio=lambda_ratio)
    naive = Schedule().schedule_maker(jobs, fleet)
    result = {
        "naive_ms": round(naive.makespan()),
        "planned_ms": round(heft.makespan()),
        "lost": None,
    }
    if fail_worker is not None:
        kept = []
        for p in heft.placements:
            if p.begin >= fail_at_ms:
                continue
            if p.worker_id == fail_worker and p.end > fail_at_ms:
                result["lost"] = p.job.id
                continue
            kept.append(p)
        # une tâche gardée a forcément ses dépendances gardées, sauf si l'une vient d'être perdue
        down = {fail_worker: fail_at_ms + RESTART_MS}
        heft = Schedule().replan(jobs, fleet, kept, fail_at_ms, down, lambda_ratio)
    result["makespan_ms"] = round(heft.makespan())
    result["workers"] = [f"{w.category}_0" for w in fleet]
    result["jobs"] = [_as_dict(p) for p in sorted(heft.placements, key=lambda p: p.begin)]
    return result
