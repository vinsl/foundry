"""Ouvrier `repo-stats` : statistiques d'un dépôt GitHub (exercice AWS Lambda de Vincent).

Entrée (event) :
    {"run_id": "2026-12-03T10-12-44Z", "id": "repo-stats-robot",
     "repo": "vinsl/autonomous-ball-collector-robot"}

Variables d'environnement :
    GITHUB_TOKEN_PARAM  nom du paramètre SSM (SecureString) qui contient le jeton GitHub
    BRICKS_BUCKET       bucket S3 des briques

À faire :
    1. Lire le jeton : aws.client("ssm"), paramètre déchiffré.
    2. Appeler https://api.github.com/repos/{repo} puis .../repos/{repo}/languages
       avec `urllib.request.urlopen` et l'en-tête `Authorization: Bearer <jeton>` (délai : 10 s).
    3. Écrire la brique avec aws.client("s3"), clé `bricks/{run_id}/{id}.json`, type
       `application/json` :
       {"id": ..., "repo": ..., "stars": <stargazers_count>, "pushed_at": ..., "languages": {...}}
    4. Retourner {"id": ..., "key": ...}.
"""

from workers import aws  # noqa: F401  (à utiliser dans l'exercice)


def handler(event: dict, context: object) -> dict:
    raise NotImplementedError
