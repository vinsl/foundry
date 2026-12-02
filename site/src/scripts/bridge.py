# Seul pont entre le navigateur et le paquet `foundry` (exécuté par Pyodide).
import json

from foundry.fleet import FLEET
from foundry.scene import clean, company_for, decor_for, simulate


def run(request: str, data: str) -> str:
    asked, known = json.loads(request), json.loads(data)
    company, role, project = (clean(asked[k]) for k in ("company", "role", "project"))
    result = simulate(
        company,
        role,
        project,
        FLEET,
        known["traces"],
        asked.get("fail_worker"),
        asked.get("fail_at_ms", 0),
        asked.get("cost", 0),
    )
    result["company"] = company_for(company, known["catalog"])
    result["decor"] = decor_for(role, project, known["catalog"])
    result["inputs"] = {"company": company, "role": role, "project": project}
    return json.dumps(result)
