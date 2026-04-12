"""
Offline transformation pipeline: reads the 3 O*NET Excel source files
and generates versioned, runtime-ready YAML artifacts.

Usage:
    python scripts/generate_onet_artifacts.py [--output-dir data/generated]
"""
from __future__ import annotations

import argparse
import sys
from datetime import datetime, timezone
from pathlib import Path

import openpyxl
import yaml

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
REPO_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_OUTPUT_DIR = REPO_ROOT / "data" / "generated"

EXCEL_DIR = REPO_ROOT
OCCUPATION_XLSX = EXCEL_DIR / "Occupation Data.xlsx"
INTERESTS_XLSX = EXCEL_DIR / "Interests.xlsx"
WORK_STYLES_XLSX = EXCEL_DIR / "Work Styles.xlsx"

# ---------------------------------------------------------------------------
# RIASEC dimension mapping
# ---------------------------------------------------------------------------
RIASEC_MAP = {
    "Realistic": "R",
    "Investigative": "I",
    "Artistic": "A",
    "Social": "S",
    "Enterprising": "E",
    "Conventional": "C",
}

# ---------------------------------------------------------------------------
# Work Style → Big Five mapping (see docs/architecture/workstyle-to-big5-contract.md)
# ---------------------------------------------------------------------------
WORKSTYLE_TO_BIG5 = {
    "Innovation": "O",
    "Intellectual Curiosity": "O",
    "Tolerance for Ambiguity": "O",
    "Achievement Orientation": "C_big5",
    "Dependability": "C_big5",
    "Attention to Detail": "C_big5",
    "Cautiousness": "C_big5",
    "Leadership Orientation": "E_big5",
    "Social Orientation": "E_big5",
    "Initiative": "E_big5",
    "Cooperation": "A_big5",
    "Empathy": "A_big5",
    "Humility": "A_big5",
    "Sincerity": "A_big5",
    "Integrity": "A_big5",
    "Stress Tolerance": "N",
    "Self-Control": "N",
    "Adaptability": "N",
    "Optimism": "N",
    "Perseverance": "N",
}

BIG5_DIMENSIONS = ("O", "C_big5", "E_big5", "A_big5", "N")
RIASEC_DIMENSIONS = ("R", "I", "A", "S", "E", "C")

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
NOW_ISO = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
TODAY = datetime.now(timezone.utc).strftime("%Y.%m.%d")
VERSION = "v1"


def _round4(v: float) -> float:
    return round(v, 4)


def _save(data: dict, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        yaml.dump(data, f, default_flow_style=False, sort_keys=False, allow_unicode=True)
    print(f"  -> {path}")


# ---------------------------------------------------------------------------
# 1. Occupation Catalog
# ---------------------------------------------------------------------------
def generate_occupation_catalog(output_dir: Path) -> list[dict]:
    wb = openpyxl.load_workbook(str(OCCUPATION_XLSX), read_only=True, data_only=True)
    ws = wb.active
    rows = list(ws.iter_rows(min_row=2, values_only=True))
    wb.close()

    occupations = []
    for row in rows:
        code, title, desc = row[0], row[1], row[2]
        if not code or not title:
            continue
        occupations.append({
            "onet_soc_code": str(code).strip(),
            "title": str(title).strip(),
            "description": str(desc).strip() if desc else "",
            "related_role_families": [],
        })

    artifact = {
        "identity_version": f"onet-generated-{TODAY}-{VERSION}",
        "source_file": "Occupation Data.xlsx",
        "generated_at": NOW_ISO,
        "transform_version": VERSION,
        "occupations": occupations,
    }
    _save(artifact, output_dir / "occupation_catalog.yaml")
    print(f"  Occupations: {len(occupations)}")
    return occupations


# ---------------------------------------------------------------------------
# 2. Interest Profiles (from Interests.xlsx)
# ---------------------------------------------------------------------------
def generate_interest_profiles(output_dir: Path, occupations: list[dict]) -> list[dict]:
    wb = openpyxl.load_workbook(str(INTERESTS_XLSX), read_only=True, data_only=True)
    ws = wb.active
    rows = list(ws.iter_rows(min_row=2, values_only=True))
    wb.close()

    # Build code -> title map
    code_titles = {o["onet_soc_code"]: o["title"] for o in occupations}

    # Collect OI rows and IH rows
    # Interests.xlsx columns:
    # 0: O*NET-SOC Code, 1: Title, 2: Element ID, 3: Element Name,
    # 4: Scale ID, 5: Scale Name, 6: Data Value, 7: Date, 8: Domain Source
    oi_data: dict[str, dict[str, dict]] = {}  # code -> {element_name: {value, date}}
    ih_data: dict[str, dict[str, int]] = {}  # code -> {rank_label: rank_value}

    for row in rows:
        code = str(row[0]).strip() if row[0] else None
        if not code:
            continue
        element_name = str(row[3]).strip() if row[3] else None
        scale_id = str(row[4]).strip() if row[4] else None
        data_value = row[6]
        date_str = str(row[7]).strip() if row[7] else None

        if scale_id == "OI" and element_name in RIASEC_MAP:
            if code not in oi_data:
                oi_data[code] = {}
            # Handle duplicates: keep latest by date
            existing = oi_data[code].get(element_name)
            if existing is None or (date_str and date_str > existing.get("date", "")):
                oi_data[code][element_name] = {"value": float(data_value) if data_value is not None else 0.0, "date": date_str or ""}

        elif scale_id == "IH":
            if code not in ih_data:
                ih_data[code] = {}
            ih_data[code][element_name] = int(data_value) if data_value is not None else 0

    # Build entries
    entries = []
    occupation_codes = {o["onet_soc_code"] for o in occupations}

    for code in sorted(oi_data.keys()):
        if code not in occupation_codes:
            continue  # inner join: must be in Occupation Data

        profile: dict[str, float] = {}
        for element_name, riasec_dim in RIASEC_MAP.items():
            raw = oi_data[code].get(element_name, {}).get("value", 0.0)
            profile[riasec_dim] = _round4(raw / 9.0)  # normalize 0-9 -> 0-1

        # Build high-point metadata (optional)
        ih_info = {}
        ih_by_code = ih_data.get(code, {})
        rank_labels = {
            "First Interest High-Point": "first",
            "Second Interest High-Point": "second",
            "Third Interest High-Point": "third",
        }
        reverse_riasec = {v: k for k, v in RIASEC_MAP.items()}
        for ih_name, short in rank_labels.items():
            rank_val = ih_by_code.get(ih_name, 0)
            # IH values 1-6 map to RIASEC order: 1=R,2=I,3=A,4=S,5=E,6=C
            riasec_order = ["R", "I", "A", "S", "E", "C"]
            ih_info[short] = riasec_order[rank_val - 1] if 1 <= rank_val <= 6 else None

        entries.append({
            "onet_soc_code": code,
            "title": code_titles.get(code, ""),
            "interest_profile": profile,
            "interest_high_points": ih_info,
        })

    artifact = {
        "interest_profile_version": f"onet-generated-{TODAY}-{VERSION}",
        "source_file": "Interests.xlsx",
        "generated_at": NOW_ISO,
        "transform_version": VERSION,
        "normalization_policy": "divide_by_9",
        "similarity_metric": "pearson-correlation-normalized-v1",
        "entries": entries,
    }
    _save(artifact, output_dir / "occupation_interest_profiles.yaml")
    print(f"  Interest profiles: {len(entries)}")
    return entries


# ---------------------------------------------------------------------------
# 3. Work Styles Raw (from Work Styles.xlsx)
# ---------------------------------------------------------------------------
def generate_workstyles_raw(output_dir: Path, occupations: list[dict]) -> tuple[list[dict], dict[str, dict]]:
    wb = openpyxl.load_workbook(str(WORK_STYLES_XLSX), read_only=True, data_only=True)
    ws = wb.active
    rows = list(ws.iter_rows(min_row=2, values_only=True))
    wb.close()

    # Work Styles.xlsx columns:
    # 0: O*NET-SOC Code, 1: Title, 2: Element ID, 3: Element Name,
    # 4: Scale ID, 5: Scale Name, 6: Data Value, 7: Date, 8: Domain Source

    # Phase 1: collect all WI and DR values
    wi_data: dict[str, dict[str, float]] = {}  # code -> {element_name: raw_value}
    dr_data: dict[str, dict[str, int]] = {}    # code -> {element_name: rank}

    for row in rows:
        code = str(row[0]).strip() if row[0] else None
        if not code:
            continue
        element_name = str(row[3]).strip() if row[3] else None
        scale_id = str(row[4]).strip() if row[4] else None
        data_value = row[6]

        if scale_id == "WI" and element_name:
            if code not in wi_data:
                wi_data[code] = {}
            wi_data[code][element_name] = float(data_value) if data_value is not None else 0.0
        elif scale_id == "DR" and element_name:
            if code not in dr_data:
                dr_data[code] = {}
            dr_data[code][element_name] = int(data_value) if data_value is not None else 0

    # Phase 2: min-max normalize per element across all occupations
    occupation_codes = {o["onet_soc_code"] for o in occupations}
    all_elements = set()
    for code_values in wi_data.values():
        all_elements.update(code_values.keys())

    # Compute min/max per element
    elem_min_max: dict[str, tuple[float, float]] = {}
    for elem in all_elements:
        values = [wi_data[code].get(elem, 0.0) for code in wi_data if code in occupation_codes]
        if values:
            elem_min_max[elem] = (min(values), max(values))
        else:
            elem_min_max[elem] = (0.0, 1.0)

    # Phase 3: build normalized entries
    entries = []
    element_min_max = {}  # for use in workfit derivation
    for code in sorted(wi_data.keys()):
        if code not in occupation_codes:
            continue

        raw_scores = wi_data[code]
        norm_scores = {}
        for elem, raw_val in raw_scores.items():
            lo, hi = elem_min_max[elem]
            if hi == lo:
                norm_scores[elem] = 0.5
            else:
                norm_scores[elem] = _round4((raw_val - lo) / (hi - lo))

        dr_info = dr_data.get(code, {})

        entries.append({
            "onet_soc_code": code,
            "work_style_scores": {k: norm_scores.get(k, 0.0) for k in sorted(norm_scores.keys())},
            "distinctiveness_ranks": dr_info,
        })

    artifact = {
        "workstyles_source_version": f"onet-generated-{TODAY}-{VERSION}",
        "source_file": "Work Styles.xlsx",
        "generated_at": NOW_ISO,
        "transform_version": VERSION,
        "normalization_policy": "min-max-across-occupations",
        "entries": entries,
    }
    _save(artifact, output_dir / "occupation_workstyles_raw.yaml")
    print(f"  Work styles raw entries: {len(entries)}")
    return entries, elem_min_max


# ---------------------------------------------------------------------------
# 4. Work-Fit Profiles (derived from workstyles via Big Five mapping)
# ---------------------------------------------------------------------------
def generate_workfit_profiles(
    output_dir: Path,
    workstyles_entries: list[dict],
    elem_min_max: dict[str, tuple[float, float]],
) -> list[dict]:
    """Derive Big Five + EQ profiles from work-style scores."""

    # Group work-style elements by Big Five dimension
    big5_groups: dict[str, list[str]] = {}
    for elem, dim in WORKSTYLE_TO_BIG5.items():
        big5_groups.setdefault(dim, []).append(elem)

    entries = []
    for ws_entry in workstyles_entries:
        code = ws_entry["onet_soc_code"]
        scores = ws_entry["work_style_scores"]

        # Derive Big Five via mean of mapped elements
        big5_profile = {}
        for dim in BIG5_DIMENSIONS:
            mapped_elements = big5_groups.get(dim, [])
            if mapped_elements:
                vals = [scores.get(elem, 0.5) for elem in mapped_elements]
                big5_profile[dim] = _round4(sum(vals) / len(vals))
            else:
                big5_profile[dim] = 0.5

        # EQ profile: placeholder neutral values (EQ is not derived from O*NET work styles)
        eq_profile = {
            "self_awareness": 0.5,
            "empathy": 0.5,
            "regulation": 0.5,
            "conflict_handling": 0.5,
        }

        entries.append({
            "onet_soc_code": code,
            "work_style_profile": big5_profile,
            "eq_profile": eq_profile,
        })

    artifact = {
        "workfit_mapping_version": f"onet-derived-big5-eq-{TODAY}-{VERSION}",
        "source_file": "Work Styles.xlsx",
        "generated_at": NOW_ISO,
        "transform_version": VERSION,
        "derivation_artifact": f"onet-derived-big5-eq-{TODAY}-{VERSION}",
        "mapping_artifact": "docs/architecture/workstyle-to-big5-contract.md",
        "mapping_date": NOW_ISO[:10],
        "derivation_method": "mean-of-mapped-workstyles-normalized",
        "entries": entries,
    }
    _save(artifact, output_dir / "occupation_workfit_profiles.yaml")
    print(f"  Work-fit profiles: {len(entries)}")
    return entries


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main(output_dir: Path) -> None:
    print(f"Generating O*NET artifacts -> {output_dir}")
    print()

    print("1. Occupation Catalog ...")
    occupations = generate_occupation_catalog(output_dir)

    print("2. Interest Profiles ...")
    interest_entries = generate_interest_profiles(output_dir, occupations)

    print("3. Work Styles Raw ...")
    workstyles_entries, elem_min_max = generate_workstyles_raw(output_dir, occupations)

    print("4. Work-Fit Profiles (derived) ...")
    generate_workfit_profiles(output_dir, workstyles_entries, elem_min_max)

    print()
    print("Done. Generated artifacts are in:", output_dir)
    print()
    print("Next steps:")
    print("  - Review the generated YAML files for sanity")
    print("  - Update runtime config to prefer generated over fixture artifacts")
    print("  - Run: career-dna-poc recommend data/fixtures/sample_user_responses.json")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Generate O*NET runtime artifacts from Excel sources")
    parser.add_argument("--output-dir", type=str, default=str(DEFAULT_OUTPUT_DIR), help="Output directory for generated YAML")
    args = parser.parse_args()
    main(Path(args.output_dir))
