# Analyseur de frais d'arbitrage FFBB

Script Python qui analyse les fichiers PDF de frais d'arbitrage mensuels fournis par la FFBB et génère un CSV de synthèse par équipe et par compétition.

## Prérequis

- Python 3.11+

## Installation

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Utilisation

```bash
python analyse_frais.py <fichier.pdf> [-o sortie.csv]
```

**Arguments :**

| Argument | Description |
|----------|-------------|
| `fichier.pdf` | Fichier PDF mensuel fourni par la FFBB |
| `-o`, `--output` | Chemin du CSV de sortie (défaut : même nom que le PDF avec extension `.csv`) |

**Exemples :**

```bash
# Génère samples/2026-01.csv
python analyse_frais.py samples/2026-01.pdf

# Fichier de sortie personnalisé
python analyse_frais.py samples/2026-01.pdf -o janvier_2026.csv
```

## Format du CSV généré

Une ligne par équipe × compétition.

| Colonne | Description | Exemple |
|---------|-------------|---------|
| `mois` | Mois du fichier FFBB au format `YYYY-MM` | `2026-01` |
| `equipe` | Code de l'équipe | `U11F`, `SenM`, `U9Mx` |
| `competition` | Nom de la coupe ou numéro de division | `Coupe Vercaemer`, `D7`, `Pré-régionale` |
| `nb_matchs_total` | Nombre total de matchs joués | `4` |
| `nb_matchs_arbitres_ffbb` | Matchs avec arbitres FFBB rémunérés (frais > 0€) | `3` |

### Codes équipes

Le code équipe est construit à partir de la catégorie d'âge et du genre :

| Genre | Suffixe |
|-------|---------|
| Féminine | `F` |
| Masculine | `M` |
| Mixte | `Mx` |

Exemples : `U9F`, `U11M`, `U13M`, `U15F`, `U18M`, `SenF`, `SenM`, `U9Mx`

### Valeurs de la colonne `competition`

| Valeur CSV | Correspond à |
|------------|--------------|
| `Coupe Vercaemer` | Coupe Vercaemer (jeunes) |
| `Coupe Hochard` | Coupe Hochard (seniors féminins) |
| `Coupe Maillard` | Coupe Maillard (cadets U18) |
| `D1`, `D2`, `D3`, `D7`… | Championnat départemental — numéro de division (D1 = Pré-régionale) |

## Exemple de sortie

Pour le fichier `2026-01.pdf` (janvier 2026) :

```
mois,equipe,competition,nb_matchs_total,nb_matchs_arbitres_ffbb
2026-01,U11F,Coupe Vercaemer,1,1
2026-01,U11M,Coupe Vercaemer,1,1
2026-01,SenF,D3,4,4
2026-01,U11F,D7,4,3
2026-01,U15F,D7,4,4
2026-01,U18F,D2,3,3
2026-01,U9F,D7,3,0
2026-01,SenM,D3,3,3
2026-01,U11M,D7,4,3
2026-01,U13M,D7,3,2
2026-01,U15M,D7,2,0
2026-01,U18M,D2,4,4
2026-01,U9Mx,D7,4,0
2026-01,SenM,Pré-régionale,3,3
```

> Les catégories U9 et U9 Mixte ont `nb_matchs_arbitres_ffbb = 0` car la FFBB ne rémunère pas les arbitres pour ces catégories.
