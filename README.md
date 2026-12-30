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

Asset       Last close   Performance    vs benchmark    Volatility    Sharpe
MSFT            459.54        -5.66%       -12.02 pp        35.29%      0.01
NVDA            140.48       -25.36%       -31.73 pp        55.02%     -0.27
NASDAQ       24,967.57        +6.36%        +0.00 pp        22.23%      0.39
```

Les valeurs sont calculées à partir des cours téléchargés. Un indicateur de risque non défini
est affiché sous la forme `N/A`.

`pp` signifie points de pourcentage : l'écart entre la performance de l'action et celle de l'indice.

## Dashboard

```bash
python -m marketpulse.dashboard
```

Puis ouvrir http://127.0.0.1:8050 dans le navigateur.

- Le graphique montre les trois séries en base 100. Le menu permet de choisir la période affichée : 1 mois, 3 mois, 6 mois ou 1 an.
- Les cartes (performance, écart à l'indice, volatilité, Sharpe) sont toujours calculées sur un an.
- Si Yahoo Finance ne répond pas et que la copie enregistrée est utilisée, un message rouge le signale.
- Le dashboard ne calcule rien lui-même : tout vient de `build_market_snapshot()` dans `main.py`.

![Dashboard MarketPulse](docs/dashboard.png)

## Indicateurs

| Indicateur | Calcul |
|---|---|
| Performance | (dernier cours / premier cours − 1) × 100 |
| Performance relative | performance de l'actif − performance de l'indice |
| Base 100 | cours / premier cours × 100, pour comparer des actifs de prix différents |
| Rendement quotidien | (cours du jour / cours de la veille − 1) × 100 |
| Volatilité annualisée | écart-type empirique des rendements quotidiens (n − 1) × √252, en % |
| Ratio de Sharpe annualisé | (rendement quotidien moyen × 252 − taux sans risque annuel) / volatilité annualisée |

On suppose 252 séances de bourse par an. Comme dans le cours, le Sharpe utilise le
rendement quotidien moyen annualisé (arithmétique), et non la performance cumulée
affichée dans le tableau. Le taux sans risque est fixé à 0 % par défaut, pour comparer
les trois actifs sur la même base. Il est paramétrable en pourcentage annuel
(par exemple, `risk_free_rate=3` pour 3 %).

Les indicateurs utilisent les rendements calculés sur la période sélectionnée. Il faut
au moins trois cours pour calculer la volatilité (deux rendements). Si la série est
trop courte, les deux indicateurs valent `None` dans le snapshot ; si la volatilité
est nulle, elle vaut 0 et le Sharpe vaut `None`. Le terminal affiche `N/A`
pour ces valeurs non définies.

Exemple : les cours 100, 110 et 99 donnent +10 % puis −10 %, soit une volatilité
annualisée de √(200 × 252) ≈ 224,50 % et un Sharpe de 0 avec un taux sans risque nul.

Les cours sont ceux de clôture, hors dividendes. Seules les dates communes aux trois actifs sont gardées.

## Données

Chaque téléchargement réussi est enregistré dans `data/raw/`. Si Yahoo Finance ne répond pas, cette copie est utilisée et l'affichage le signale.

Pour comparer d'autres actifs, modifier `data/instruments.json`, puis ajouter leur symbole Yahoo dans `src/marketpulse/providers/yahoo_provider.py`.

## Structure

```text
data/instruments.json         actions et indice comparés
src/marketpulse/
├── main.py                   assemble les résultats et les affiche
├── dashboard.py              dashboard Dash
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
| Gabriel Edmond | dashboard |
| Arthur Vanlaeres | analyse du risque |

Chaque partie suit le même chemin : une issue, une branche, une pull request relue, puis un merge dans `main`.
