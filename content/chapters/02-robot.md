---
order: 2
slug: robot
title: "Le robot devient autonome"
robot: "Administration système d'un robot, autonomie, détection d'objets"
period: "Avril – juin 2025"
place: "Rimuel, Aix-en-Provence (stage de 12 semaines)"
links:
  - { label: "Dépôt GitHub", url: "https://github.com/vinsl/autonomous-ball-collector-robot" }
bricks: [repo-stats-robot, diagram-robot, thumbnail-robot, chapter-robot]
confidential: false
draft: true  # brouillon de Claude à partir de tes faits : réécris puis supprime cette ligne
---
Chez Rimuel, j'ai travaillé sur un robot ramasseur de balles. L'architecture du firmware ESP32 venait de mon maître de stage ; je l'ai corrigée et étendue : matrice d'erreurs, arrêt sûr, commandes G-Code.

Le robot embarque un Raspberry Pi 5 sous Linux et une détection YOLOv5 entraînée sur Roboflow (plus de 90 %).
