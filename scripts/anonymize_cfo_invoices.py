#!/usr/bin/env python3
"""
Vision 2030 — Offline CFO Sample Invoice Anonymizer (Zero-Dependency Python 3)
==============================================================================
Safely masks vendor identities, GSTIN PAN segments, and sensitive banking/contact
columns across one or more ERP CSV exports (TallyPrime, Zoho Books, SAP, NetSuite)
100% offline before sharing 100-500 historical records for a 30-Day AP Pilot.
"""

import argparse
import csv
import json
import re
import sys
from pathlib import Path
from typing import Dict, List, Tuple

DROP_COL_PATTERNS = (
    "bank", "account_no", "acct_no", "acc_no", "ifsc", "upi", "iban", "swift",
    "beneficiary", "email", "e-mail", "phone", "mobile", "tel", "contact",
    "address", "addr", "street", "notes", "remarks", "narration", "memo",
    "contract_term", "pan_no", "vendor_pan", "supplier_pan"
)

VENDOR_NAME_PATTERNS = (
    "vendor_name", "supplier_name", "party_name", "vendor", "supplier",
    "party", "ledger_name", "creditor_name"
)

GSTIN_PATTERNS = (
    "gstin", "gst_no", "gst_number", "vendor_gst", "supplier_gst", "party_gst"
)

GSTIN_REGEX = re.compile(r"^([0-3][0-9])([A-Z]{5}[0-9]{4}[A-Z])([0-9A-Z]{3})$")


def normalize_header(header: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", header.strip().lower()).strip("_")


def classify_column(header: str) -> str:
    norm = normalize_header(header)
    if norm in ("pan", "vendor_pan", "supplier_pan"):
        return "drop"
    if any(p in norm for p in GSTIN_PATTERNS):
        return "gstin"
    if any(p in norm for p in DROP_COL_PATTERNS):
        return "drop"
    if norm in VENDOR_NAME_PATTERNS or any(norm.endswith("_" + p) or norm.startswith(p + "_") for p in ("vendor", "supplier", "party")):
        if not any(k in norm for k in ("id", "code", "gst", "state", "invoice")):
            return "vendor_name"
    return "keep"


def mask_gstin(value: str) -> str:
    raw = value.strip().upper()
    if not raw:
        return ""
    m = GSTIN_REGEX.match(raw)
    if m:
        return f"{m.group(1)}XXXXXXXXXX{m.group(3)}"
    if len(raw) == 15:
        return f"{raw[:2]}XXXXXXXXXX{raw[12:]}"
    return "MASKED_GSTIN"


def get_vendor_token(raw_name: str, vendor_map: Dict[str, str]) -> str:
    cleaned = re.sub(r"\s+", " ", raw_name.strip())
    if not cleaned:
        return ""
    key = cleaned.lower()
    if key not in vendor_map:
        vendor_map[key] = f"VENDOR_{len(vendor_map) + 1:03d}"
    return vendor_map[key]


def anonymize_csv(
    input_path: Path,
    output_path: Path,
    vendor_map: Dict[str, str],
    keep_gstin: bool = False,
) -> Tuple[int, List[str], List[str]]:
    with input_path.open("r", encoding="utf-8-sig", newline="") as fin:
        reader = csv.DictReader(fin)
        if not reader.fieldnames:
            raise ValueError(f"Empty or headerless CSV: {input_path}")

        col_actions = {col: classify_column(col) for col in reader.fieldnames}
        kept_cols = [col for col in reader.fieldnames if col_actions[col] != "drop"]
        dropped_cols = [col for col in reader.fieldnames if col_actions[col] == "drop"]
        masked_cols = [col for col in kept_cols if col_actions[col] in ("vendor_name", "gstin")]

        output_path.parent.mkdir(parents=True, exist_ok=True)
        row_count = 0
        with output_path.open("w", encoding="utf-8", newline="") as fout:
            writer = csv.DictWriter(fout, fieldnames=kept_cols)
            writer.writeheader()
            for row in reader:
                out_row = {}
                for col in kept_cols:
                    val = row.get(col, "") or ""
                    action = col_actions[col]
                    if action == "vendor_name":
                        out_row[col] = get_vendor_token(val, vendor_map)
                    elif action == "gstin":
                        out_row[col] = val.strip().upper() if keep_gstin else mask_gstin(val)
                    else:
                        out_row[col] = val
                writer.writerow(out_row)
                row_count += 1

    return row_count, dropped_cols, masked_cols


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Offline zero-dependency CSV anonymizer for Vision 2030 30-Day AP Pilot."
    )
    parser.add_argument("inputs", nargs="+", help="One or more ERP CSV files")
    parser.add_argument("-o", "--output-dir", default="anonymized_pilot_exports", help="Output folder")
    parser.add_argument("--keep-gstin", action="store_true", help="Keep full GSTINs intact")
    args = parser.parse_args()

    out_dir = Path(args.output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    vendor_map: Dict[str, str] = {}

    for src in args.inputs:
        src_path = Path(src)
        if not src_path.is_file():
            print(f"[ERROR] File not found: {src_path}", file=sys.stderr)
            return 1
        dst_path = out_dir / f"anon_{src_path.name}"
        rows, dropped, masked = anonymize_csv(src_path, dst_path, vendor_map, keep_gstin=args.keep_gstin)
        print(f"[OK] {src_path.name} -> {dst_path} | rows={rows} | masked={masked or ['none']} | dropped={dropped or ['none']}")

    map_path = out_dir / "vendor_map_KEEP_PRIVATE.json"
    reverse_map = {token: name for name, token in vendor_map.items()}
    with map_path.open("w", encoding="utf-8") as mf:
        json.dump(reverse_map, mf, indent=2, ensure_ascii=False)

    print(f"\nDone. Unique vendors pseudonymized: {len(vendor_map)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
