// Rassemble ce que le site publie : dernière construction réelle, traces, catalogue, wheel, Pyodide.
import { cpSync, existsSync, mkdirSync, readdirSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const site = join(dirname(fileURLToPath(import.meta.url)), "..");
const root = join(site, "..");
const pub = join(site, "public", "data");
const generated = join(site, "src", "generated");
const json = (path) => JSON.parse(readFileSync(path, "utf-8"));

for (const dir of [pub, generated]) {
  rmSync(dir, { recursive: true, force: true });
  mkdirSync(dir, { recursive: true });
}

const tracesDir = join(root, "content", "traces");
const traces = existsSync(tracesDir)
  ? readdirSync(tracesDir).filter((f) => f.endsWith(".json")).sort().map((f) => json(join(tracesDir, f)))
  : [];

// RUN_DIR : sortie de `make construire` (artefact de la CI). Sans elle, pas de briques.
const run = process.env.RUN_DIR ?? join(root, "build", "run");
let trace = null;
const bricks = {};
if (existsSync(join(run, "trace.json"))) {
  trace = json(join(run, "trace.json"));
  const folder = join(run, "bricks", trace.run_id);
  if (existsSync(folder)) {
    cpSync(folder, join(pub, "bricks"), { recursive: true });
    for (const name of readdirSync(folder)) bricks[name] = true;
  }
  cpSync(join(run, "trace.json"), join(pub, "trace.json"));
} else {
  console.warn("Pas de construction dans", run, ": site sans briques ni making-of.");
}

const wheels = existsSync(join(root, "dist")) ? readdirSync(join(root, "dist")).filter((f) => f.endsWith(".whl")) : [];
if (wheels.length !== 1) throw new Error("Un seul wheel attendu dans dist/ (make wheel)");
cpSync(join(root, "dist", wheels[0]), join(pub, "foundry.whl"));

const pyodide = join(site, "node_modules", "pyodide");
mkdirSync(join(pub, "pyodide"));
for (const name of ["pyodide.mjs", "pyodide.asm.mjs", "pyodide.asm.wasm", "python_stdlib.zip", "pyodide-lock.json"]) {
  cpSync(join(pyodide, name), join(pub, "pyodide", name));
}

const catalog = json(join(root, "workers", "data", "scenes.json"));
writeFileSync(join(pub, "scene-data.json"), JSON.stringify({ catalog, traces: trace ? [...traces, trace] : traces }));
writeFileSync(join(generated, "build.json"), JSON.stringify({ trace, bricks }));
writeFileSync(join(generated, "companies.json"), JSON.stringify(catalog.companies.map((c) => c.name)));
