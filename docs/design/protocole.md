# Protocole de design (phase 7)

But : converger en peu d'allers-retours, une décision à la fois, toujours jugée **en contexte**
(jamais une police ou un robot isolé). Outil : l'atelier, `make atelier` puis
http://localhost:4400/atelier/ (il faut `make site` une fois pour les vraies briques).

## Comment tu m'orientes
L'atelier affiche un code, par exemple `P2 F1 T18 R2 S1 A1`. Pour chaque tour, tu me renvoies :

```
Code : P2 F1 T18 R2 S1 A1
Garder : <ce qui marche, en quelques mots>
Changer : <ce qui gêne, en quelques mots>   (« plus chaud », « trop enfantin », « illisible sur mobile »…)
```

Le ressenti suffit, pas besoin de solution. Je propose alors **3 variantes au plus** autour de ton choix,
et on referme le tour en **2 allers-retours au plus**. Chaque décision va dans `PROGRESS.md` > Décisions.

## Les tours, dans l'ordre
| Tour | Axe | Codes | Critère de choix |
|---|---|---|---|
| 0 | Références | — | 2 ou 3 sites ou illustrations que tu aimes, 3 adjectifs visés, 1 chose à éviter |
| 1 | Ambiance : fond, couleurs, police, taille | P, F, T | Lisible 10 min sans fatigue ; « sérieux mais mémorable » pour un recruteur cloud |
| 2 | Robot : style, puis évolution sur les 7 chapitres | R | Reconnaissable à 40 px ; on voit qu'il grandit sans lire la légende |
| 3 | Scènes | S | La scène dit le lieu et le rôle en 3 s ; elle reste vraie (aucune donnée inventée) |
| 4 | Animation | A | Sert l'histoire (le robot est construit, les ouvriers travaillent) ; jamais bloquante |
| 5 | Test réel | — | Voir ci-dessous |

L'ambiance passe en premier : elle contraint tout le reste. Le robot avant les scènes : il y apparaît.

## Tour 5 : test réel, sur le site appliqué
- Téléphone et ordinateur, mode sombre du système compris.
- Test des 5 secondes : montrer le haut de page à quelqu'un, lui demander qui tu es et ce que fait le site.
- Contrastes AA vérifiés (je les mesure), `prefers-reduced-motion` respecté, navigation au clavier.
- Poids de la page hors Pyodide < 500 Ko ; polices auto-hébergées (pas de Google Fonts en production).

## Ce qui est déjà fixé (cahier des charges, docs/scenes.md)
- Le robot de Vincent grandit d'un chapitre à l'autre ; chaque scène a un robot collègue, le robot du projet,
  des affiches, la stack, des traces de chantier.
- Couleur de l'entreprise du recruteur dans sa scène ; texte saisi affiché en texte brut.
- Honnêteté : « composée par l'ouvrier … », pas de courbe sans données, `capteur` reste générique.
