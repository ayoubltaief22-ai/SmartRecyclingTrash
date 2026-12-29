# Prototype école — 2 bacs

**Configuration active : papier recyclable vs reste.**

Deux compartiments physiques ; l’IA apprend **4 étiquettes** (atelier élèves), puis `config/sorting.json` envoie tout vers le bac **1** ou **2**.

## Routing actuel

| Classe reconnue | Bac | En classe |
|-----------------|-----|-----------|
| `papier` | **1** | Papier / carton propre → recyclage |
| `organique` | **2** | Biodéchets (pas dans le bac papier) |
| `dechet` | **2** | Résiduel souillé |
| `autre` | **2** | Plastique, métal, ou confiance faible |

La console affiche la classe détaillée ; le servo n’ouvre que le bac **1** (papier) ou **2** (reste).

## Mécanique / GPIO

- Trappe en **Y** ou clapet : **2 servos** (bac 1 = pin 13, bac 2 = pin 12 par défaut).
- LED : **vert** = bac papier, **bleu** = reste, **orange** = incertain (`autre` / faible confiance).

## Dataset

1. Photos prises **dans le prototype** (même lumière que la soutenance).
2. Dossiers `training/data/train/organique`, `papier`, `dechet`, `autre`.
3. Beaucoup d’exemples **`papier`** propres et **`dechet`** souillés : l’IA doit surtout ne pas envoyer un mouchoir dans le bac papier.

### Astuce bac papier

Mettre surtout dans `papier/` : journal, feuilles blanches, carton plat **non gras**.  
Carton pizza gras → dossier `dechet` (va au bac 2 même si c’est du carton).

## Variante « compost » (option)

`organique` → bac **1**, tout le reste → bac **2** : inverser les `"bin"` dans `sorting.json` et renommer `physical_bins`.

## Passage à 4 bacs

Copier `config/sorting.4bacs.example.json` vers `sorting.json`.