# MarketPulse

MarketPulse compare un instrument financier à son indice de référence sur la même période : rendement, performance relative et évolution en base 100. Par défaut : Apple (AAPL) face au S&P 500, sur un mois de données quotidiennes.

Projet du module Python, Git, Linux (ESILV A4).

## Installation

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Utilisation

```bash
# Comparaison à partir de l'échantillon local (données pédagogiques)
python src/marketpulse/main.py

# Données Yahoo Finance (connexion internet nécessaire)
python src/marketpulse/providers/yahoo_provider.py
```

## Structure

```text
data/sample/                  données d'exemple
src/marketpulse/
├── main.py                   assemble les données et affiche la comparaison
├── analytics.py              rendement, base 100, performance relative
└── providers/
    ├── bloomberg_provider.py échantillon Bloomberg fourni par le cours
    └── yahoo_provider.py     données Yahoo Finance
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
