# MarketPulse

MarketPulse compare deux instruments financiers à un indice de référence sur la même période : performance, performance relative et évolution en base 100. Par défaut : Microsoft (MSFT) et NVIDIA (NVDA) face au NASDAQ Composite, sur un an de données quotidiennes.

Projet du module Python, Git, Linux (ESILV A4).

## Installation

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Utilisation

```bash
python -m marketpulse.main
```

Les cours viennent de Yahoo Finance (clôtures hors dividendes). Chaque téléchargement réussi est enregistré dans `data/raw/`. Si Yahoo ne répond pas, cette copie est utilisée et l'affichage le signale.

Pour comparer d'autres instruments, modifier `data/instruments.json`, puis ajouter leur symbole Yahoo dans `providers/yahoo_provider.py`.

## Structure

```text
data/instruments.json         instruments et indice comparés
src/marketpulse/
├── main.py                   assemble les résultats et les affiche
├── market_data.py            charge et aligne les cours, copie de secours
├── analytics.py              performance, base 100, performance relative
└── providers/
    ├── yahoo_provider.py     données Yahoo Finance
    └── bloomberg_provider.py échantillon Bloomberg des TD (optionnel)
tests/                        tests unitaires
```

## Origine du code

Le code de départ vient du dépôt d'équipe des TD précédents, [esilv-marketpulse-g06-t03](https://github.com/hasaddd20/esilv-marketpulse-g06-t03), lui-même issu du dépôt du cours, `tawounfouet/esilv-marketpulse`.

| Fichier | Auteur principal |
|---|---|
| `providers/yahoo_provider.py` | @hugodussart72-crypto |
| `analytics.py` | @hasaddd20 |
| `main.py`, `providers/bloomberg_provider.py` | @arthurvlrs05-rgb |
| `data/sample/` | équipe pédagogique |

L'intégration continue, les tests et les évolutions suivantes ont été ajoutés dans ce dépôt.
