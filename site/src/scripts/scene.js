// Scène recruteur : tout texte saisi passe par textContent, jamais par innerHTML.
import bridge from "./bridge.py?raw";

const form = document.getElementById("scene-form");
const $ = (id) => document.getElementById(id);
const data = `${form.dataset.base.replace(/\/$/, "")}/data`;
const MAIL = "vincentselucas@gmail.com"; // adresse du CV public
let python; // chargé au premier usage
let last;

async function load() {
  const { loadPyodide } = await import(/* @vite-ignore */ `${data}/pyodide/pyodide.mjs`);
  const pyodide = await loadPyodide({ indexURL: `${data}/pyodide/` });
  const [wheel, known] = await Promise.all([
    fetch(`${data}/foundry.whl`).then((r) => r.arrayBuffer()),
    fetch(`${data}/scene-data.json`).then((r) => r.text()),
  ]);
  pyodide.unpackArchive(wheel, "wheel");
  pyodide.runPython(bridge);
  const run = pyodide.globals.get("run");
  return (request) => JSON.parse(run(JSON.stringify(request), known));
}

function draw(result) {
  const total = Math.max(...result.jobs.map((j) => j.end_ms), 1);
  $("scene-timeline").replaceChildren(
    ...result.workers.map((worker) => {
      const lane = document.createElement("div");
      lane.className = "lane";
      const name = document.createElement("b");
      name.textContent = worker;
      const track = document.createElement("div");
      track.className = "track";
      for (const job of result.jobs.filter((j) => j.worker === worker)) {
        const bar = document.createElement("span");
        bar.className = "bar";
        bar.textContent = bar.title = job.id;
        bar.style.left = `${(100 * job.start_ms) / total}%`;
        bar.style.width = `${(100 * (job.end_ms - job.start_ms)) / total}%`;
        track.append(bar);
      }
      lane.append(name, track);
      return lane;
    }),
  );
}

async function build(request) {
  $("scene-status").textContent = "Chargement de Python dans le navigateur…";
  try {
    python ??= load();
    const result = (await python)(request);
    last = { request, result };
    const { company, role, project } = result.inputs;
    const seconds = (ms) => `${(ms / 1000).toFixed(1)} s`;
    document.documentElement.style.setProperty("--accent", result.company.color);
    $("scene-title").textContent = `${company} — ${role} — ${project}`;
    $("scene-decor").src = `${data}/bricks/scene-assets-${result.decor}.svg`;
    $("scene-summary").textContent =
      `Plan : ${seconds(result.makespan_ms)} · naïf : ${seconds(result.naive_ms)}` +
      (request.fail_worker
        ? ` · ${request.fail_worker} est tombé${result.lost ? ` pendant « ${result.lost} »` : ""}, replanifié (prévu : ${seconds(result.planned_ms)})`
        : "");
    draw(result);
    const link = new URL(location.pathname, location.origin);
    link.search = new URLSearchParams(result.inputs);
    link.hash = "suite";
    const subject = encodeURIComponent(`Proposition : ${role} chez ${company}`);
    const body = encodeURIComponent(`Bonjour Vincent,\n\nProjet : ${project}\nLa scène : ${link}\n`);
    $("scene-mail").href = `mailto:${MAIL}?subject=${subject}&body=${body}`;
    $("scene-result").hidden = false;
    $("scene-status").textContent = "";
  } catch (error) {
    console.error(error);
    python = undefined;
    $("scene-status").textContent = "La simulation n'a pas pu démarrer dans ce navigateur.";
  }
}

form.addEventListener("submit", (event) => {
  event.preventDefault();
  const fields = Object.fromEntries(new FormData(form));
  build({ ...fields, cost: Number(fields.cost) });
});

$("scene-fail").addEventListener("click", () => {
  // panne au milieu d'une tâche tirée au hasard
  const request = { ...last.request, fail_worker: undefined };
  python.then((run) => {
    const jobs = run(request).jobs;
    const job = jobs[Math.floor(Math.random() * jobs.length)];
    build({ ...request, fail_worker: job.worker, fail_at_ms: (job.start_ms + job.end_ms) / 2 });
  });
});

// lien de scène : ?company=…&role=…&project=…
const params = new URLSearchParams(location.search);
if (["company", "role", "project"].every((k) => params.get(k))) {
  for (const k of ["company", "role", "project"]) form.elements[k].value = params.get(k).slice(0, 40);
  form.requestSubmit();
}
