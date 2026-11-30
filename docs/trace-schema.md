# Schéma de `trace.json` (figé — toute évolution = ADR)

Produit par l'orchestrateur à chaque construction réelle, publié avec le site. Le portfolio ne lit que ce fichier.

```json
{
  "schema_version": 1,
  "run_id": "2026-12-03T10-12-44Z",
  "commit": "a1b2c3d",
  "ci_url": "https://github.com/vinsl/foundry/actions/runs/123",
  "started_at": "2026-12-03T10:12:44Z",
  "workers": [
    {"id": "M_2", "type": "M", "memory_mb": 1769}
  ],
  "jobs": [
    {
      "id": "thumbnail-robot",
      "chapter": "robot",
      "type": "thumbnail",
      "deps": [],
      "worker": "M_2",
      "cold_start_s": 0.4,
      "start_s": 0.4,
      "end_s": 6.1,
      "status": "ok",
      "attempts": 1
    }
  ],
  "totals": {
    "makespan_s": 38.2,
    "cost_usd": 0.004,
    "naive_makespan_s": 61.0,
    "naive_cost_usd": 0.005
  }
}
```

| Champ | Règle |
|---|---|
| `status` | `ok` · `failed` · `retried` |
| `start_s`, `end_s` | début et fin d'exécution, en secondes depuis `started_at`, mesurés (jamais estimés) |
| `cold_start_s` | initialisation mesurée juste avant `start_s`, non comprise dans `end_s - start_s` ; 0 si l'instance était chaude |
| `worker` | `<type>_<numéro d'instance à partir de 0>`, comme dans l'ordonnanceur ; chaque `worker` figure dans `workers` |
| `naive_*` | plan naïf **calculé** sur les mêmes durées mesurées (pas exécuté) |
| `cost_usd` | prix Lambda GB-seconde × mémoire × durée facturée |
