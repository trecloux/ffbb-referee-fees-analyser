# FFBB Referee Fees Analyser

## Project context

Tool for the treasurer of a French basketball club (WILLEMS ALS). Each month, the FFBB (Fédération Française de Basketball) sends a PDF listing referee fees per match. This script parses that PDF and produces a summary CSV.

## Running the script

```bash
source .venv/bin/activate
python analyse_frais.py <file.pdf> [-o output.csv]
```

## CSV output columns

| Column | Description |
|--------|-------------|
| `mois` | Month in `YYYY-MM` format |
| `id` | Identifier for the (equipe, competition) pair — `{equipe}_{competition}` with spaces as `_` |
| `equipe` | Team code (see below) |
| `competition` | Competition name (see below) |
| `nb_matchs_total` | Total matches played |
| `nb_matchs_arbitres_ffbb` | Matches with paid FFBB referees (fees > 0€) |
| `cout` | Total referee cost for this team/competition in euros (`.` as decimal separator) |

## Team codes (`equipe`)

Built from age category + gender:
- Youth: `U9F`, `U9M`, `U11F`, `U11M`, `U13M`, `U15F`, `U15M`, `U18F`, `U18M`
- Seniors: `SF` (féminine), `SM` (masculine)
- Mixte categories use `M` suffix (e.g. `U9M`)

## Competition values

- `Coupe Vercaemer`, `Coupe Hochard`, `Coupe Maillard` — cup name extracted from PDF
- `D1`, `D2`, `D3`, `D7`… — départemental championship division number
  - Pré-régionale = D1
  - Départementale without explicit division number = D1

## PDF structure

Each page contains one table. Three row types:
1. **Section header** (blue): `row[0] == "Championnat"` — skipped
2. **Match row**: `row[3]` matches `DD/MM/YYYY` — parsed for competition name and fees
3. **Referee row**: `row[6-7]` contain referee name — ignored

The `A Parts Egales` value (`row[10]`) is the fee owed by the club per match. Sum across matches = `cout`.

Competition names in cells may contain `\n` (multiline cells) — always normalize with `_normalize()` before parsing.
