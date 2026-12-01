# Image Lambda unique (exercice Docker de Vincent) : les 3 fonctions S/M/L l'utilisent,
# seul le handler change (`CMD`, surchargé par Terraform plus tard).
# Valider : `make image` doit afficher « OK ».

# 1. Image de base : celle d'AWS pour Python 3.12 (elle contient l'émulateur Lambda et boto3).
FROM public.ecr.aws/lambda/python:3.12

# 2. Copier le dossier `workers/` dans ${LAMBDA_TASK_ROOT}/workers/ (variable définie par l'image
#    de base ; le dossier `workers/` doit rester un paquet importable).
COPY workers/ ${LAMBDA_TASK_ROOT}/workers/

# 3. Handler par défaut, au format `module.fonction`, sous forme de liste JSON.
CMD ["workers.repo_stats.handler"]
