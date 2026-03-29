#!/usr/bin/env python3
"""
Analyse les fichiers PDF de frais d'arbitrage FFBB et génère un CSV
avec une ligne par équipe × compétition.
"""

import argparse
import csv
import re
import sys
from pathlib import Path

import pdfplumber


DATE_RE = re.compile(r"\d{2}/\d{2}/\d{4}")
PERIOD_RE = re.compile(r"Du\s+\d{2}/(\d{2})/(\d{4})")


def extract_month(pdf) -> str:
    """Extrait le mois depuis l'en-tête de la première page (ex: '2026-01')."""
    text = pdf.pages[0].extract_text() or ""
    m = PERIOD_RE.search(text)
    if not m:
        raise ValueError("Impossible de trouver la période dans le PDF.")
    month, year = m.group(1), m.group(2)
    return f"{year}-{month}"


def parse_parts_egales(value) -> float:
    """Convertit une valeur de cellule en float (gère None, vide, '18,9')."""
    if not value:
        return 0.0
    cleaned = str(value).strip().replace(",", ".")
    try:
        return float(cleaned)
    except ValueError:
        return 0.0


def _normalize(competition_raw: str) -> str:
    """Remplace les sauts de ligne par des espaces et réduit les espaces multiples."""
    return re.sub(r"\s+", " ", competition_raw).strip()


def derive_equipe(competition_raw: str) -> str:
    """Dérive le code équipe depuis le nom de la compétition.

    Exemples :
        'Coupe Vercaemer U11 Féminine 1er Tour'      → 'U11F'
        'COUPE HOCHARD SENIORS FEMININS - 2ème TOUR' → 'SenF'
        'Départementale masculine seniors'            → 'SenM'
        'Départementale mixte U9 - Division 7'        → 'U9Mx'
    """
    raw_lower = _normalize(competition_raw).lower()

    age_match = re.search(r"u(\d+)", raw_lower)
    if age_match:
        age = f"U{age_match.group(1)}"
    elif "seniors" in raw_lower or "cadets" in raw_lower \
            or "pré régionale" in raw_lower or "pre regionale" in raw_lower:
        age = "Sen"
    else:
        age = "?"

    if re.search(r"f[eé]minin", raw_lower):
        gender = "F"
    else:
        gender = "M"

    if age == "Sen":
        return ("SF" if gender == "F" else "SM")
    return age + gender


def derive_competition(competition_raw: str) -> str:
    """Dérive la compétition depuis le nom complet.

    Coupes  → nom de la coupe (ex: 'Coupe Vercaemer', 'Coupe Hochard')
    Championnats → numéro de division (ex: 'D7', 'D3') ou 'Pré-régionale'

    Exemples :
        'Coupe Vercaemer U11 Féminine 1er Tour'            → 'Coupe Vercaemer'
        'COUPE HOCHARD SENIORS FEMININS - 2ème TOUR'       → 'Coupe Hochard'
        'Départementale féminine U11 - Division 7 - ...'   → 'D7'
        'Départementale masculine seniors - Division 3'    → 'D3'
        'Pré régionale masculine'                          → 'Pré-régionale'
    """
    normalized = _normalize(competition_raw)
    normalized_lower = normalized.lower()

    # Coupe : extraire "Coupe <Nom>" depuis le début
    coupe_match = re.match(r"(coupe\s+\w+)", normalized, re.IGNORECASE)
    if coupe_match:
        # Mettre en forme : "Coupe Vercaemer", "Coupe Hochard"…
        words = coupe_match.group(1).split()
        return " ".join(w.capitalize() for w in words)

    # Pré-régionale = championnat départemental Division 1
    if "pré régionale" in normalized_lower or "pre regionale" in normalized_lower:
        return "D1"

    # Championnat : extraire le numéro de division (défaut D1 si non précisé)
    div_match = re.search(r"Division\s+(\d+)", normalized, re.IGNORECASE)
    if div_match:
        return f"D{div_match.group(1)}"

    return "D1"


def analyse_pdf(pdf_path: Path) -> tuple[str, dict]:
    """Analyse un PDF et retourne (mois, données agrégées).

    données agrégées : {(equipe, competition): [nb_total, nb_avec_frais]}
    """
    with pdfplumber.open(pdf_path) as pdf:
        mois = extract_month(pdf)
        stats: dict[tuple[str, str], list[int]] = {}

        for page in pdf.pages:
            table = page.extract_table()
            if not table:
                continue

            for row in table:
                # Ignorer les lignes trop courtes
                if not row or len(row) < 11:
                    continue

                # Ignorer les en-têtes de section (fond bleu)
                if row[0] and row[0].strip() == "Championnat":
                    continue

                # Ligne de match : la colonne D.Renc (index 3) contient une date
                if row[3] and DATE_RE.match(str(row[3]).strip()):
                    competition_raw = (row[0] or "").strip()
                    if not competition_raw:
                        continue

                    equipe = derive_equipe(competition_raw)
                    competition = derive_competition(competition_raw)
                    key = (equipe, competition)

                    parts_egales = parse_parts_egales(row[10])
                    has_fees = parts_egales > 0.0

                    if key not in stats:
                        stats[key] = [0, 0, 0.0]
                    stats[key][0] += 1
                    if has_fees:
                        stats[key][1] += 1
                    stats[key][2] += parts_egales

    return mois, stats


def write_csv(output_path: Path, mois: str, stats: dict) -> None:
    """Écrit le CSV de synthèse."""
    with open(output_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["mois", "equipe", "categorie", "genre", "competition", "nb_matchs_total", "nb_matchs_arbitres_ffbb", "cout"])
        for (equipe, competition), (total, avec_frais, cout) in stats.items():
            m = re.match(r"^(U\d+|S)(F|M)$", equipe)
            categorie, genre = (m.group(1), m.group(2)) if m else (equipe, "")
            writer.writerow([mois, equipe, categorie, genre, competition, total, avec_frais, f"{cout:.2f}"])


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Analyse un PDF de frais d'arbitrage FFBB et génère un CSV."
    )
    parser.add_argument("pdf", type=Path, help="Chemin vers le fichier PDF FFBB")
    parser.add_argument(
        "-o", "--output", type=Path, default=None,
        help="Chemin du fichier CSV de sortie (défaut : même nom que le PDF avec extension .csv)"
    )
    args = parser.parse_args()

    if not args.pdf.exists():
        print(f"Erreur : fichier introuvable : {args.pdf}", file=sys.stderr)
        sys.exit(1)

    output_path = args.output or args.pdf.with_suffix(".csv")

    print(f"Analyse de {args.pdf}...")
    mois, stats = analyse_pdf(args.pdf)
    write_csv(output_path, mois, stats)

    print(f"CSV généré : {output_path}")
    print(f"  {len(stats)} ligne(s) écrite(s) pour le mois {mois}")


if __name__ == "__main__":
    main()
