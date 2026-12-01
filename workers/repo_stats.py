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

import json
import os
import urllib.request

from workers import aws


def _get(url, jeton):
    """Appel GET à l'API GitHub avec le jeton d'accès."""
    req = urllib.request.Request(url, headers={"Authorization": f"Bearer {jeton}"})
    with urllib.request.urlopen(req, timeout=10) as response:
        return json.load(response)


def handler(event: dict, context: object) -> dict:
    run_id = event["run_id"]
    repo = event["repo"]
    id = event["id"]
    github_token = aws.client("ssm").get_parameter(
        Name=os.environ["GITHUB_TOKEN_PARAM"], WithDecryption=True
    )["Parameter"]["Value"]
    repo_data = _get(f"https://api.github.com/repos/{repo}", github_token)
    languages_data = _get(f"https://api.github.com/repos/{repo}/languages", github_token)
    aws.client("s3").put_object(
        Bucket=os.environ["BRICKS_BUCKET"],
        Key=f"bricks/{run_id}/{id}.json",
        Body=json.dumps(
            {
                "id": id,
                "repo": repo,
                "stars": repo_data["stargazers_count"],
                "pushed_at": repo_data["pushed_at"],
                "languages": languages_data,
            }
        ),
        ContentType="application/json",
    )
    return {"id": id, "key": f"bricks/{run_id}/{id}.json"}
