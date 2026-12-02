// La scène planifiée dans Pyodide, avec le vrai wheel : doit prendre moins d'une seconde.
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { loadPyodide } from "pyodide";

const read = (path) => readFileSync(new URL(path, import.meta.url));
const pyodide = await loadPyodide();
pyodide.unpackArchive(new Uint8Array(read("../public/data/foundry.whl")), "wheel");
pyodide.runPython(read("../src/scripts/bridge.py").toString());
const run = pyodide.globals.get("run");
const known = read("../public/data/scene-data.json").toString();
const request = JSON.stringify({ company: "Thales", role: "Ingénieur Cloud", project: "plateforme", fail_worker: "M_0", fail_at_ms: 500 });

const start = performance.now();
const result = JSON.parse(run(request, known));
const ms = performance.now() - start;
assert.equal(result.jobs.length, 7);
assert.equal(result.decor, "serveurs");
assert.ok(ms < 1000, `${ms} ms`);
console.log(`OK : scène planifiée dans Pyodide en ${ms.toFixed(0)} ms`);
