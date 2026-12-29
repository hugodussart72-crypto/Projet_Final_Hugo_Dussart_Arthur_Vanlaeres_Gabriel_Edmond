# MarketPulse

[![Release](https://github.com/hugodussart72-crypto/Projet_Final_Hugo_Dussart_Arthur_Vanlaeres_Gabriel_Edmond/actions/workflows/release.yml/badge.svg)](https://github.com/hugodussart72-crypto/Projet_Final_Hugo_Dussart_Arthur_Vanlaeres_Gabriel_Edmond/actions/workflows/release.yml)

MarketPulse compare deux actions à un indice boursier sur un an et répond à une question simple : **ont-elles fait mieux ou moins bien que le marché ?**

Par défaut, l'application compare Microsoft (MSFT) et NVIDIA (NVDA) au NASDAQ Composite, à partir des cours quotidiens de Yahoo Finance.

Projet final du module Python, Git, Linux (ESILV, A4).

## Installation

Il faut Git et Python 3.12 ou plus.

```bash
git clone https://github.com/hugodussart72-crypto/Projet_Final_Hugo_Dussart_Arthur_Vanlaeres_Gabriel_Edmond.git
cd Projet_Final_Hugo_Dussart_Arthur_Vanlaeres_Gabriel_Edmond
```

Linux, macOS ou WSL :

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Windows (PowerShell) :

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Utilisation

```bash
python -m marketpulse.main
```

Exemple de résultat, le 29 décembre 2026 en cours de séance :

```text
=== MarketPulse ===
Source : Yahoo Finance (remote)
Period : 2025-12-29 to 2026-12-29

Asset       Last close   Performance    vs benchmark
MSFT            461.61        -5.23%       -11.84 pp
NVDA            141.15       -25.01%       -31.61 pp
NASDAQ       25,024.22        +6.60%        +0.00 pp
```

`pp` signifie points de pourcentage : l'écart entre la performance de l'action et celle de l'indice.

## Indicateurs

| Indicateur | Calcul |
|---|---|
| Performance | (dernier cours / premier cours − 1) × 100 |
| Performance relative | performance de l'actif − performance de l'indice |
| Base 100 | cours / premier cours × 100, pour comparer des actifs de prix différents |

Les cours sont ceux de clôture, hors dividendes. Seules les dates communes aux trois actifs sont gardées.

## Données

Chaque téléchargement réussi est enregistré dans `data/raw/`. Si Yahoo Finance ne répond pas, cette copie est utilisée et l'affichage le signale.

Pour comparer d'autres actifs, modifier `data/instruments.json`, puis ajouter leur symbole Yahoo dans `src/marketpulse/providers/yahoo_provider.py`.

## Structure

```text
data/instruments.json         actions et indice comparés
src/marketpulse/
├── main.py                   assemble les résultats et les affiche
├── market_data.py            charge et aligne les cours, copie de secours
├── analytics.py              calcul des indicateurs
└── providers/
    ├── yahoo_provider.py     données Yahoo Finance
    └── bloomberg_provider.py échantillon Bloomberg (optionnel)
tests/                        tests unitaires
scripts/next_version.sh       calcul de la prochaine version
.github/workflows/            intégration continue
```

## Tests et intégration continue

Les mêmes vérifications tournent en local et sur GitHub :

```bash
ruff format .
ruff check .
pytest -q
```

- **Sur chaque branche et chaque pull request :** `lint` (ruff), puis `test` (pytest).
- **À chaque merge dans `main` :** la même CI, puis la création du tag de version.

Le début des messages de commit détermine la version :

| Message | Effet | Exemple |
|---|---|---|
| `fix:` | correction | v0.1.0 → v0.1.1 |
| `feat:` | nouvelle fonctionnalité | v0.1.1 → v0.2.0 |
| `feat!:` | changement incompatible | v0.2.0 → v1.0.0 |
| `docs:`, `test:`, `ci:`, `chore:` | pas de nouvelle version | |

## Équipe

| Membre | Partie |
|---|---|
| Hugo Dussart | intégration continue, données, assemblage |
| Gabriel Edmond | analyse du risque |
| Arthur Vanlaeres | dashboard |

Chaque partie suit le même chemin : une issue, une branche, une pull request relue, puis un merge dans `main`.
