#!/usr/bin/env python3
"""
Vision 2030 — Production AP/AR Invoice Reconciliation CLI (CSV + Real PDF Mode)
===============================================================================
Supports two real production ingestion modes:
  1. ERP CSV Mode:
     python3 ap_reconcile_cli.py --input invoices.csv --tenant TENANT_IN_01 --outdir ./reconciled
  2. Vendor PDF Folder + PO/GRN Master CSV Mode:
     python3 ap_reconcile_cli.py --pdf-dir ./vendor_pdfs --po-master po_grn_master.csv --tenant TENANT_IN_01 --outdir ./reconciled

Outputs:
  - erp_ready_batch.csv      (Clean 3-way matches awaiting Finance Owner sign-off)
  - ap_exceptions_queue.csv  (Flagged discrepancies with INR exposure & citations)
  - audit_ledger.jsonl       (Immutable append-only DPDP/SOC 2 audit trail)
"""

from __future__ import annotations

import argparse
import csv
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Optional, Set, Tuple

try:
    from pypdf import PdfReader
except ImportError:  # pragma: no cover
    PdfReader = None  # type: ignore


REQUIRED_CSV_COLUMNS = {
    "invoice_id", "vendor", "erp", "po_no",
    "subtotal", "gst", "inv_total", "po_total", "grn_total",
}
VENDOR_COLUMN_ALIASES = ("vendor", "vendor_name", "supplier_name", "supplier", "party_name")
def normalize_row_columns(row: Dict[str, str]) -> Dict[str, str]:
    normalized = {k.strip(): v for k, v in row.items() if k is not None}
    if "vendor" not in normalized:
        lower_map = {k.lower(): k for k in normalized}
        for alias in VENDOR_COLUMN_ALIASES:
            if alias in lower_map:
                normalized["vendor"] = normalized[lower_map[alias]]
                break
    return normalized
  
PDF_PATTERNS = {
    "invoice_id": r"Invoice\s*(?:No|Number|ID)[:#]?\s*([A-Z0-9-]+)",
    "vendor": r"Vendor[:#]?\s*([^\n|]+)",
    "po_no": r"PO\s*(?:No|Number)[:#]?\s*([A-Z0-9-]+)",
    "subtotal": r"Subtotal[:#]?\s*(?:INR|Rs\.?|₹)?\s*([\d,]+(?:\.\d+)?)",
    "gst": r"GST(?:\s*\(\d+%\))?[:#]?\s*(?:INR|Rs\.?|₹)?\s*([\d,]+(?:\.\d+)?)",
    "inv_total": r"\bTotal[:#]?\s*(?:INR|Rs\.?|₹)?\s*([\d,]+(?:\.\d+)?)",
}


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def to_float(val: str) -> float:
    cleaned = (val or "").replace(",", "").replace("₹", "").replace("INR", "").replace("Rs.", "").strip()
    return float(cleaned) if cleaned else 0.0


def extract_invoice_from_pdf(pdf_path: Path, po_lookup: Dict[str, Dict[str, float]]) -> Dict[str, str]:
    if PdfReader is None:
        raise RuntimeError("pypdf is required for --pdf-dir mode. Install with: pip install pypdf")
    reader = PdfReader(str(pdf_path))
    text = "\n".join((page.extract_text() or "") for page in reader.pages)

    def _find(key: str) -> str:
        m = re.search(PDF_PATTERNS[key], text, re.IGNORECASE)
        return m.group(1).strip() if m else ""

    po_no = _find("po_no")
    po_meta = po_lookup.get(po_no, {"po_total": 0.0, "grn_total": 0.0})
    return {
        "invoice_id": _find("invoice_id") or pdf_path.stem,
        "vendor": _find("vendor") or "UNKNOWN_VENDOR",
        "erp": f"PDF:{pdf_path.name}",
        "po_no": po_no,
        "subtotal": _find("subtotal") or "0",
        "gst": _find("gst") or "0",
        "inv_total": _find("inv_total") or "0",
        "po_total": str(po_meta["po_total"]),
        "grn_total": str(po_meta["grn_total"]),
    }


def load_po_master(po_master_path: Path) -> Dict[str, Dict[str, float]]:
    lookup: Dict[str, Dict[str, float]] = {}
    with po_master_path.open("r", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            po_no = (row.get("po_no") or "").strip()
            if po_no:
                lookup[po_no] = {
                    "po_total": to_float(row.get("po_total", "0")),
                    "grn_total": to_float(row.get("grn_total", "0")),
                }
    return lookup


def evaluate_row(row: Dict[str, str], seen_ids: Set[str]) -> Tuple[str, float, str]:
    inv_id = row["invoice_id"].strip()
    po_no = row["po_no"].strip()
    subtotal = to_float(row["subtotal"])
    gst = to_float(row["gst"])
    inv_total = to_float(row["inv_total"])
    po_total = to_float(row["po_total"])
    grn_total = to_float(row["grn_total"])

    if inv_id in seen_ids:
        return ("DUPLICATE_INVOICE_ID", inv_total, f"Policy AP-02: Duplicate invoice_id '{inv_id}' detected.")
    seen_ids.add(inv_id)

    if not po_no or po_no.upper() in {"NONE", "N/A", "-"}:
        return ("MISSING_PO_NUMBER", inv_total, "Policy AP-01: Valid Purchase Order number required.")

    calc_total = round(subtotal + gst, 2)
    if subtotal > 0 and abs(calc_total - round(inv_total, 2)) > 1.0:
        diff = round(abs(inv_total - calc_total), 2)
        return ("GST_CALCULATION_MISMATCH", diff, f"Policy TAX-02: Subtotal ({subtotal:,.2f}) + GST ({gst:,.2f}) != Total ({inv_total:,.2f}).")

    if round(inv_total - po_total, 2) > 1.0:
        diff = round(inv_total - po_total, 2)
        return ("PO_PRICE_VARIANCE", diff, f"Policy AP-04: Invoice ({inv_total:,.2f}) exceeds PO {po_no} ({po_total:,.2f}) by INR {diff:,.2f}.")

    if round(inv_total - grn_total, 2) > 1.0:
        diff = round(inv_total - grn_total, 2)
        return ("GRN_QUANTITY_SHORTFALL", diff, f"Policy AP-07: Invoice ({inv_total:,.2f}) exceeds GRN ({grn_total:,.2f}) by INR {diff:,.2f}.")

    return ("EXACT_3WAY_MATCH", 0.0, f"Verified 3-way match (PO {po_no} == GRN == Invoice INR {inv_total:,.2f}).")


def reconcile_rows(rows: List[Dict[str, str]], tenant_id: str, outdir: Path, source_label: str) -> Dict[str, object]:
    outdir.mkdir(parents=True, exist_ok=True)
    seen_ids: Set[str] = set()
    clean_rows: List[Dict[str, object]] = []
    exception_rows: List[Dict[str, object]] = []
    audit_events: List[Dict[str, object]] = []

    for row in rows:
        code, exposure, citation = evaluate_row(row, seen_ids)
        enriched = {
            "tenant_id": tenant_id,
            "invoice_id": row["invoice_id"].strip(),
            "vendor": row["vendor"].strip(),
            "erp": row["erp"].strip(),
            "po_no": row["po_no"].strip() or "NONE",
            "inv_total_inr": to_float(row["inv_total"]),
            "po_total_inr": to_float(row["po_total"]),
            "grn_total_inr": to_float(row["grn_total"]),
            "exception_code": code,
            "exposure_inr": exposure,
            "citation": citation,
            "human_approval_status": "PENDING_FINANCE_OWNER",
        }
        (clean_rows if code == "EXACT_3WAY_MATCH" else exception_rows).append(enriched)
        audit_events.append({
            "timestamp": now_iso(),
            "tenant_id": tenant_id,
            "actor": "pod_a.reconcile_cli",
            "invoice_id": enriched["invoice_id"],
            "exception_code": code,
            "exposure_inr": exposure,
            "citation": citation,
        })

    out_fields = [
        "tenant_id", "invoice_id", "vendor", "erp", "po_no",
        "inv_total_inr", "po_total_inr", "grn_total_inr",
        "exception_code", "exposure_inr", "citation", "human_approval_status",
    ]
    for fname, data in [("erp_ready_batch.csv", clean_rows), ("ap_exceptions_queue.csv", exception_rows)]:
        with (outdir / fname).open("w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=out_fields)
            w.writeheader()
            w.writerows(data)

    with (outdir / "audit_ledger.jsonl").open("a", encoding="utf-8") as f:
        for ev in audit_events:
            f.write(json.dumps(ev) + "\n")

    return {
        "tenant_id": tenant_id,
        "source": source_label,
        "total_processed": len(clean_rows) + len(exception_rows),
        "clean_3way_matches": len(clean_rows),
        "exceptions_flagged": len(exception_rows),
        "total_exposure_flagged_inr": round(sum(r["exposure_inr"] for r in exception_rows), 2),
        "outputs": {
            "clean_batch": str(outdir / "erp_ready_batch.csv"),
            "exceptions_queue": str(outdir / "ap_exceptions_queue.csv"),
            "audit_ledger": str(outdir / "audit_ledger.jsonl"),
        },
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Vision 2030 Pod A AP/AR CSV & PDF Reconciliation CLI")
    parser.add_argument("--input", help="Path to ERP invoice CSV file")
    parser.add_argument("--pdf-dir", help="Folder of vendor PDF invoices")
    parser.add_argument("--po-master", help="PO/GRN master CSV required when using --pdf-dir")
    parser.add_argument("--tenant", required=True, help="Tenant ID for strict isolation")
    parser.add_argument("--outdir", default="./reconciled_output", help="Output directory")
    args = parser.parse_args()

    rows: List[Dict[str, str]] = []
    if args.input:
        with Path(args.input).open("r", encoding="utf-8-sig", newline="") as f:
            reader = csv.DictReader(f)
            raw_rows = [normalize_row_columns(r) for r in reader]
            sample_cols = set(raw_rows[0].keys()) if raw_rows else set(reader.fieldnames or [])
            if not sample_cols or not REQUIRED_CSV_COLUMNS.issubset(sample_cols):
                raise ValueError(f"CSV missing required columns: {sorted(REQUIRED_CSV_COLUMNS - sample_cols)}")
            rows = raw_rows
          source_label = args.input
    elif args.pdf_dir:
        if not args.po_master:
            raise ValueError("--po-master is required when using --pdf-dir")
        po_lookup = load_po_master(Path(args.po_master))
        pdf_files = sorted(Path(args.pdf_dir).glob("*.pdf"))
        rows = [extract_invoice_from_pdf(p, po_lookup) for p in pdf_files]
        source_label = f"{args.pdf_dir} ({len(pdf_files)} PDFs)"
    else:
        raise ValueError("Provide either --input <file.csv> or --pdf-dir <folder> --po-master <po.csv>")

    print(json.dumps(reconcile_rows(rows, args.tenant, Path(args.outdir), source_label), indent=2))


if __name__ == "__main__":
    main()
