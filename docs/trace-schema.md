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
    {"id": "L-1", "type": "L", "memory_mb": 3008}
  ],
  "jobs": [
    {
      "id": "thumbnail-robot",
      "chapter": "robot",
      "type": "thumbnail",
      "deps": [],
      "worker": "M-2",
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
| `start_s`, `end_s` | secondes depuis `started_at`, mesurées (jamais estimées) |
| `naive_*` | plan naïf **calculé** sur les mêmes durées mesurées (pas exécuté) |
| `cost_usd` | prix Lambda GB-seconde × mémoire × durée facturée |
