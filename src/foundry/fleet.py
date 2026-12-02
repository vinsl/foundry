"""Les trois types d'ouvriers (Lambdas S/M/L), communs à la CLI, à la CI et au navigateur.

Valeurs de départ ; les vitesses sont ensuite apprises des traces (`foundry.learn`).
`work` est en ms sur la référence M (1769 Mo = 1 vCPU) ; en dessous, la part de CPU est
proportionnelle à la mémoire. `price` = mémoire en Go. Concurrence 3 par fonction.
"""

from foundry.jobs import MEMORY
from foundry.workers import WorkerType

USD_PER_GB_SECOND = 0.0000166667

FLEET = [
    WorkerType(
        category=category,
        pace=min(1.0, memory / MEMORY["M"]),
        price=memory / 1024,
        max_concurrency=3,
        cold_start_time=500,
    )
    for category, memory in MEMORY.items()
]
