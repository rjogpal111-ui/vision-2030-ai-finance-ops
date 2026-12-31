#!/usr/bin/env python3
"""
Vision 2030 — 30-Day Pilot ROI & Commercial Conversion Calculator (Zero-Dependency Python 3)
============================================================================================
Converts a pilot client's verified `benchmark_summary.json` (or manual monthly AP volume)
into an executive CFO ROI Brief for Day 25–30 Gate-3 / Gate-4 commercial conversion reviews.

Outputs:
  - `pilot_roi_brief.md`   (1-page Markdown executive ROI table for CFO review)
  - `pilot_roi_summary.json` (machine-readable ROI & payback figures)
"""

import argparse
import json
from pathlib import Path


def calculate_roi(
    client_name: str,
    monthly_invoices: int,
    sample_invoices: int,
    sample_exposure_inr: float,
    exception_rate_pct: float,
    mins_saved_per_invoice: float = 4.0,
    ap_hourly_cost_inr: float = 650.0,
    annual_fee_inr: float = 600000.0,
    leakage_realization_factor: float = 0.50,
) -> dict:
    scale = (monthly_invoices / sample_invoices) if sample_invoices > 0 else 1.0
    annual_gross_exposure = sample_exposure_inr * scale * 12.0
    annual_conservative_leakage_saved = annual_gross_exposure * leakage_realization_factor

    monthly_hours_saved = (monthly_invoices * mins_saved_per_invoice) / 60.0
    annual_hours_saved = monthly_hours_saved * 12.0
    annual_labor_savings_inr = annual_hours_saved * ap_hourly_cost_inr

    total_annual_benefit_inr = annual_conservative_leakage_saved + annual_labor_savings_inr
    net_annual_value_inr = total_annual_benefit_inr - annual_fee_inr
    roi_multiple = (total_annual_benefit_inr / annual_fee_inr) if annual_fee_inr > 0 else 0.0
    payback_weeks = (annual_fee_inr / (total_annual_benefit_inr / 52.0)) if total_annual_benefit_inr > 0 else 0.0

    return {
        "client_name": client_name,
        "monthly_invoices": monthly_invoices,
        "sample_invoices_audited": sample_invoices,
        "exception_rate_pct": round(exception_rate_pct, 1),
        "annual_hours_saved": round(annual_hours_saved, 1),
        "annual_labor_savings_inr": round(annual_labor_savings_inr, 2),
        "annual_gross_exposure_inr": round(annual_gross_exposure, 2),
        "annual_conservative_leakage_saved_inr": round(annual_conservative_leakage_saved, 2),
        "total_annual_benefit_inr": round(total_annual_benefit_inr, 2),
        "proposed_annual_fee_inr": round(annual_fee_inr, 2),
        "net_annual_value_inr": round(net_annual_value_inr, 2),
        "roi_multiple": round(roi_multiple, 2),
        "payback_weeks": round(payback_weeks, 1),
    }


def render_markdown_brief(roi: dict) -> str:
    return f"""# 30-Day AP Pilot ROI & Commercial Conversion Brief — {roi['client_name']}

| Metric | Verified / Projected Value |
| :--- | ---: |
| Monthly Supplier Invoice Volume | {roi['monthly_invoices']:,} invoices/month |
| Pilot Batch Audited | {roi['sample_invoices_audited']:,} anonymized invoices |
| Flagged Exception Rate | {roi['exception_rate_pct']}% |
| Annual AP Team Hours Reclaimed | {roi['annual_hours_saved']:,.1f} hrs/year |
| Annual AP Labor Savings | ₹{roi['annual_labor_savings_inr']:,.0f} |
| Conservative Annual Leakage Prevented (50% haircut) | ₹{roi['annual_conservative_leakage_saved_inr']:,.0f} |
| **Total Conservative Annual Benefit** | **₹{roi['total_annual_benefit_inr']:,.0f}** |
| Proposed Annual Subscription Fee | ₹{roi['proposed_annual_fee_inr']:,.0f} |
| **Net Annual Value to Finance** | **₹{roi['net_annual_value_inr']:,.0f}** |
| **ROI Multiple / Payback Period** | **{roi['roi_multiple']}x / {roi['payback_weeks']} weeks** |

*Conservative basis: applies a 50% realization haircut to annualized exception exposure and assumes zero ERP replacement cost (Indian-region VPC or on-premise Python deployment).*
"""


def main() -> int:
    parser = argparse.ArgumentParser(description="Vision 2030 30-Day Pilot ROI Calculator.")
    parser.add_argument("--client", required=True, help="Client display name")
    parser.add_argument("--monthly-invoices", type=int, required=True, help="Client monthly invoice volume")
    parser.add_argument("--summary-json", help="Optional path to benchmark_summary.json")
    parser.add_argument("--sample-invoices", type=int, default=250, help="Sample batch size if no summary JSON")
    parser.add_argument("--sample-exposure", type=float, default=482000.0, help="Sample INR exposure if no summary JSON")
    parser.add_argument("--exception-rate", type=float, default=11.6, help="Exception rate %% if no summary JSON")
    parser.add_argument("--annual-fee", type=float, default=600000.0, help="Proposed annual subscription in INR")
    parser.add_argument("--out-dir", default="roi_out", help="Output directory")
    args = parser.parse_args()

    sample_invoices = args.sample_invoices
    sample_exposure = args.sample_exposure
    exception_rate = args.exception_rate

    if args.summary_json:
        data = json.loads(Path(args.summary_json).read_text(encoding="utf-8"))
        sample_invoices = int(data.get("total_invoices", sample_invoices))
        sample_exposure = float(data.get("total_exposure_inr", sample_exposure))
        clean_pct = float(data.get("clean_match_pct", 100.0 - exception_rate))
        exception_rate = max(0.0, 100.0 - clean_pct)

    roi = calculate_roi(
        client_name=args.client,
        monthly_invoices=args.monthly_invoices,
        sample_invoices=sample_invoices,
        sample_exposure_inr=sample_exposure,
        exception_rate_pct=exception_rate,
        annual_fee_inr=args.annual_fee,
    )

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "pilot_roi_summary.json").write_text(json.dumps(roi, indent=2), encoding="utf-8")
    (out_dir / "pilot_roi_brief.md").write_text(render_markdown_brief(roi), encoding="utf-8")

    print(
        f"[ROI BRIEF READY] client={roi['client_name']} | benefit=₹{roi['total_annual_benefit_inr']:,.0f}/yr | "
        f"roi={roi['roi_multiple']}x | payback={roi['payback_weeks']}w"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
