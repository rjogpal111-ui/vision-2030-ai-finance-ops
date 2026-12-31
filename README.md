# Vision 2030 AI Finance Ops

**Zero-ERP-Change AP 3-Way Match & GSTR-2B ITC Reconciliation — 30-Day Read-Only Shadow Pilot (India)**

Built for Indian mid-market CFOs and finance controllers running **Tally Prime, SAP S/4HANA / ECC, Oracle NetSuite / EBS, Zoho Books, or Busy**.

## Pilot Terms (₹0 Upfront)
- **Cost:** ₹0 for the 48-hour benchmark and 30-day read-only shadow pilot
- **Turnaround:** 48-hour initial exception readout on 100–500 masked historical invoices
- **Accuracy Gate:** ≥ 95% deterministic exception detection before any commercial discussion
- **Data Erasure:** Signed DPDP Day-30 Hard-Purge Certificate confirming permanent deletion

## Six Deterministic Verification Checks
1. **Duplicate Invoices:** Flags exact and near-duplicate vendor bills, dates, and gross amounts
2. **PO Rate Drift (>0.5%):** Catches billed unit prices exceeding approved purchase order terms
3. **GRN Quantity Shortfalls:** Cross-checks invoiced quantities against warehouse goods receipt notes
4. **GSTIN & HSN Audit:** Validates 15-character GSTIN checksums, state codes, and HSN/SAC tax slabs
5. **GSTR-2B ITC Reconciliation:** Isolates at-risk input tax credits missing from supplier filings
6. **SHA-256 Audit Ledger:** Produces an immutable cryptographic trace for every cleared and held invoice

## India DPDP Act 2023 & DPDP Rules 2025 Security Boundary
- **Zero ERP Write Access:** Operates strictly on read-only historical CSV/Excel/PDF exports—zero IT tickets or ERP credentials required
- **Offline Pseudonymization:** Vendor names and GSTIN PAN segments are salted and tokenized locally on the client's workstation
- **India-Resident Isolation:** Processed strictly in Mumbai / Hyderabad regions using PostgreSQL 16 Row-Level Security (`tenant_id`)
- **Zero External LLM Training:** No invoice rows ever touch third-party public AI models

## 5-Minute Read-Only ERP Export Paths
- **Tally Prime:** `Display More Reports → Account Books → Purchase Register (Alt+E)`
- **SAP S/4HANA / ECC:** `MIR5 / FBL1N, ME2N, MB51 → Save → Local File`
- **Oracle NetSuite / EBS:** `Payables → Invoices / POs Saved Search → Export CSV`
- **Zoho Books / Busy:** `Reports → Purchases / GSTR-2B → Export CSV / XLSX`

---
*Vision 2030 AI Finance Ops · Raj, Founder & Chairman*
