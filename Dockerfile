# Image Lambda unique (exercice Docker de Vincent) : les 3 fonctions S/M/L l'utilisent,
# seul le handler change (`CMD`, surchargé par Terraform plus tard).
# Valider : `make image` doit afficher « OK ».

# 1. Image de base : celle d'AWS pour Python 3.12 (elle contient l'émulateur Lambda et boto3).
FROM public.ecr.aws/lambda/python:3.12

# Graphviz pour l'ouvrier `diagram` (ajouté par Claude).
RUN dnf install -y --releasever=latest graphviz dejavu-sans-fonts && dnf upgrade -y --releasever=latest libfontenc rpm rpm-libs sqlite-libs && dnf clean all

# pdfLaTeX et les paquets de `cv/cv.tex` pour l'ouvrier `cv-pdf` (ajouté par Claude).
RUN dnf install -y --releasever=latest --setopt=install_weak_deps=0 --nodocs texlive-pdftex texlive-latex texlive-charter \
    texlive-fontsize texlive-titlesec texlive-enumitem texlive-microtype texlive-hyperref \
    texlive-geometry texlive-graphics texlive-xcolor texlive-psnfss texlive-glyphlist texlive-dvips \
    && dnf clean all

# Pillow pour l'ouvrier `thumbnail`, version figée (ajouté par Claude).
RUN pip install --no-cache-dir pillow==13.0.0

# 2. Copier le dossier `workers/` dans ${LAMBDA_TASK_ROOT}/workers/ (variable définie par l'image
#    de base ; le dossier `workers/` doit rester un paquet importable).
COPY workers/ ${LAMBDA_TASK_ROOT}/workers/

COPY cv/cv.tex ${LAMBDA_TASK_ROOT}/cv/

# 3. Handler par défaut, au format `module.fonction`, sous forme de liste JSON.
CMD ["workers.dispatch.handler"]
