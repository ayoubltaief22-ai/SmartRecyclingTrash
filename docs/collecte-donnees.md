# Collecte de données pour SmartBinAI

Le modèle ne voit que ce que la **FNK0085** verra en production. Les photos internet ou d’autres caméras donnent souvent de mauvais résultats.

## Scène de capture

- Monter la caméra **fixe** au-dessus de la trappe de dépôt (vue plongeante).
- Garder le **même éclairage** (LED dans le couvercle si possible).
- Fond = fond réel du bac (plastique, métal) — pas une table blanche d’atelier seule.

## Par classe

| Classe | À inclure | À éviter |
|--------|-----------|----------|
| `organique` | fruits, légumes, marc de café, feuilles, pain | mains, assiettes entières |
| `papier` | journal, carton plat propre, cahier (bac 1 du prototype) | carton gras, mouchoir (→ `dechet`, bac 2) |
| `dechet` | barquette souillée, mouchoir, sac sale | objet propre recyclable → plutôt `autre` |
| `autre` | bouteille PET, canette, verre, objet inconnu | mélange de deux déchets dans une image |

## Volume conseillé

- Minimum viable : **~80–150 images par classe**.
- Mieux : **300+** avec variations (rotation, distance, plusieurs objets du même type).
- Option `data/val/` : 15–20 % des images en validation séparée.

## Bootstrap (optionnel)

Datasets publics de déchets (TrashNet, TACO, Waste Classification) peuvent pré-remplir des dossiers, puis **compléter avec vos captures** et ré-entraîner.

## Sécurité

Ne pas envoyer de données personnelles (étiquettes postales, visages) dans le jeu d’entraînement.