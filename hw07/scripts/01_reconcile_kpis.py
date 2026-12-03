"""
01_reconcile_kpis.py  -  HW7 KPI reconciliation (extends the Assignment 6 script)

Recomputes every HW7 KPI for 2024 in pandas from the raw source CSVs and compares it
to the value read from Power BI (reports/powerbi_values.csv, same measure/slice/value
format as Assignment 6).

Reconciled for 2024:
  - Page 1 cards at the firm level (slice "Year 2024"):
      Ending AUM, Ending AUM LY, AUM YoY %, Net Flows, Market Change, Organic Growth Rate
  - Flows/market split for each tier  (slice "Tier 2024 <tier>")
  - Flows/market split for each region (slice "Region 2024 <region>")
      Net Flows, Market Change, Ending AUM, Ending AUM LY
  - Page 2 cards for one tier (slice "Tier 2024 UHNW"):
      Ending Clients, Avg AUM per Client, Fee Yield (bps),
      AUM-Weighted Alpha, Alpha Signal
      (UHNW Ending AUM is already checked in the tier split above)

Outputs
  reports/kpi_reconciliation.csv   one row per measure x slice, with PASS/FAIL
  reports/extract_check.csv        data/growth_extract.csv (2024, summed to tier and
                                   region) vs. the reconciliation rows

Run from the hw07 folder (after 00_make_extract.py):
    python scripts/01_reconcile_kpis.py
"""

from pathlib import Path

import numpy as np
import pandas as pd

HW_DIR = Path(__file__).resolve().parent.parent
SRC = HW_DIR / "data" / "source"
PBI_VALUES = HW_DIR / "reports" / "powerbi_values.csv"
EXTRACT = HW_DIR / "data" / "growth_extract.csv"
OUT_RECON = HW_DIR / "reports" / "kpi_reconciliation.csv"
OUT_EXTRACT_CHECK = HW_DIR / "reports" / "extract_check.csv"

YEAR = 2024
PAGE2_TIER = "UHNW"

# Tolerance (same idea as Assignment 6): dollar amounts must match to the cent,
# counts exactly, ratios to a relative 1e-6. Change these if A6 used other values.
TOL_CURRENCY = 0.01
TOL_COUNT = 0
TOL_RATIO_REL = 1e-6

MEASURE_KIND = {
    "Ending AUM": "currency", "Ending AUM LY": "currency", "Net Flows": "currency",
    "Market Change": "currency", "Avg AUM per Client": "currency",
    "Ending Clients": "count",
    "AUM YoY %": "ratio", "Organic Growth Rate": "ratio",
    "Fee Yield (bps)": "ratio", "AUM-Weighted Alpha": "ratio",
    "Alpha Signal": "text",
}

# Alpha Signal thresholds (A6 definition): |alpha| within 2% = in line
ALPHA_BAND = 0.02


# ---------------------------------------------------------------- load + enrich
def load():
    snap = pd.read_csv(SRC / "fact_portfolio_snapshot.csv", parse_dates=["snapshot_date"])
    txn = pd.read_csv(SRC / "fact_transactions.csv", parse_dates=["txn_date"])
    fees = pd.read_csv(SRC / "fact_fees.csv", parse_dates=["fee_date"])
    client = pd.read_csv(SRC / "dim_client.csv", usecols=["client_id", "client_tier"])
    advisor = pd.read_csv(SRC / "dim_advisor.csv", usecols=["advisor_id", "region"])

    # tier via client_id; region via the fact row's OWN advisor_id (same as the model)
    def enrich(df):
        return (df.merge(client, on="client_id", how="left", validate="many_to_one")
                  .merge(advisor, on="advisor_id", how="left", validate="many_to_one"))

    snap, txn, fees = enrich(snap), enrich(txn), enrich(fees)
    for name, df in (("snapshot", snap), ("transactions", txn), ("fees", fees)):
        missing = df[["client_tier", "region"]].isna().any(axis=1).sum()
        assert missing == 0, f"{missing} {name} rows could not be matched to a tier or region"
    snap["yr"] = snap["snapshot_date"].dt.year
    txn["yr"] = txn["txn_date"].dt.year
    fees["yr"] = fees["fee_date"].dt.year
    return snap, txn, fees


def subset(df, tier=None, region=None):
    m = pd.Series(True, index=df.index)
    if tier is not None:
        m &= df["client_tier"] == tier
    if region is not None:
        m &= df["region"] == region
    return df[m]


# ---------------------------------------------------------------- measure logic
def ending_aum(snap, year):
    """Balance on the last snapshot date of the year (= [Ending AUM], LASTNONBLANK)."""
    s = snap[snap["yr"] == year]
    if s.empty:
        return np.nan
    last = s["snapshot_date"].max()
    return s.loc[s["snapshot_date"] == last, "aum"].sum()


def last_snapshot_rows(snap, year):
    s = snap[snap["yr"] == year]
    return s[s["snapshot_date"] == s["snapshot_date"].max()]


def net_flows(txn, year):
    t = txn[txn["yr"] == year]
    dep = t.loc[t["txn_type"] == "Deposit", "amount"].sum()
    wdr = t.loc[t["txn_type"] == "Withdrawal", "amount"].sum()
    return dep - wdr


def kpis(snap, txn, fees, year):
    e = ending_aum(snap, year)
    ly = ending_aum(snap, year - 1)
    nf = net_flows(txn, year)
    last = last_snapshot_rows(snap, year)
    clients = last["client_id"].nunique()

    # Fee Yield (A6): fees in the year / average month-end AUM in the year x 10,000
    monthly = snap[snap["yr"] == year].groupby("snapshot_date")["aum"].sum()
    fee_total = fees.loc[fees["yr"] == year, "amount"].sum()
    fee_yield = fee_total / monthly.mean() * 10000

    # AUM-Weighted Alpha (A6): last snapshot of the year, suspect returns excluded
    clean = last[last["is_return_suspect"] == 0]
    alpha = (clean["aum"] * clean["active_alpha_ytd"]).sum() / clean["aum"].sum()

    if pd.isna(alpha):
        signal = ""          # no clean rows -> no signal (blank, not "In line")
    elif alpha > ALPHA_BAND:
        signal = "▲ Outperforming"
    elif alpha < -ALPHA_BAND:
        signal = "▼ Underperforming"
    else:
        signal = "● In line"

    return {
        "Ending AUM": e,
        "Ending AUM LY": ly,
        "AUM YoY %": (e - ly) / ly,
        "Net Flows": nf,
        "Market Change": (e - ly) - nf,
        "Organic Growth Rate": nf / ly,
        "Ending Clients": clients,
        "Avg AUM per Client": e / clients,
        "Fee Yield (bps)": fee_yield,
        "AUM-Weighted Alpha": alpha,
        "Alpha Signal": signal,
    }


# ---------------------------------------------------------------- build expected
def pandas_values(snap, txn, fees):
    rows = []

    def add(slice_name, values, wanted):
        for m in wanted:
            rows.append({"measure": m, "slice": slice_name, "pandas_value": values[m]})

    page1 = ["Ending AUM", "Ending AUM LY", "AUM YoY %", "Net Flows",
             "Market Change", "Organic Growth Rate"]
    split = ["Net Flows", "Market Change", "Ending AUM", "Ending AUM LY"]
    page2 = ["Ending Clients", "Avg AUM per Client", "Fee Yield (bps)",
             "AUM-Weighted Alpha", "Alpha Signal"]

    add(f"Year {YEAR}", kpis(snap, txn, fees, YEAR), page1)

    for tier in sorted(snap["client_tier"].unique()):
        v = kpis(subset(snap, tier=tier), subset(txn, tier=tier), subset(fees, tier=tier), YEAR)
        add(f"Tier {YEAR} {tier}", v, split + (page2 if tier == PAGE2_TIER else []))

    for region in sorted(snap["region"].unique()):
        v = kpis(subset(snap, region=region), subset(txn, region=region),
                 subset(fees, region=region), YEAR)
        add(f"Region {YEAR} {region}", v, split)

    return pd.DataFrame(rows)


# ---------------------------------------------------------------- compare
def compare(expected, pbi):
    df = expected.merge(pbi, on=["measure", "slice"], how="left")
    out = []
    for _, r in df.iterrows():
        kind = MEASURE_KIND[r["measure"]]
        pv, pandas_val = r["value"], r["pandas_value"]
        rec = {"measure": r["measure"], "slice": r["slice"], "kind": kind,
               "powerbi_value": pv, "pandas_value": pandas_val,
               "abs_diff": np.nan, "rel_diff": np.nan}
        if pd.isna(pv) or str(pv).strip() == "":
            rec["status"] = "MISSING in powerbi_values.csv"
        elif kind == "text":
            rec["status"] = "PASS" if str(pv).strip() == str(pandas_val).strip() else "FAIL"
        else:
            pv, pandas_val = float(pv), float(pandas_val)
            diff = abs(pv - pandas_val)
            rel = diff / abs(pandas_val) if pandas_val != 0 else diff
            rec["abs_diff"], rec["rel_diff"] = diff, rel
            if kind == "currency":
                ok = diff <= TOL_CURRENCY
            elif kind == "count":
                ok = diff <= TOL_COUNT
            else:
                ok = rel <= TOL_RATIO_REL
            rec["status"] = "PASS" if ok else "FAIL"
        out.append(rec)
    return pd.DataFrame(out)


def extract_check(recon):
    """2024 rows of growth_extract.csv summed to tier and region vs. the recon rows."""
    ext = pd.read_csv(EXTRACT)
    ext = ext[ext["year"] == YEAR]
    col_for = {"Ending AUM": "ending_aum", "Ending AUM LY": "ending_aum_ly",
               "Net Flows": "net_flows", "Market Change": "market_change"}
    rows = []
    for dim, label in (("client_tier", "Tier"), ("region", "Region")):
        sums = ext.groupby(dim)[list(col_for.values())].sum()
        for seg, vals in sums.iterrows():
            for measure, col in col_for.items():
                sl = f"{label} {YEAR} {seg}"
                match = recon[(recon["measure"] == measure) & (recon["slice"] == sl)]
                pbi = float(match["powerbi_value"].iloc[0]) if not match.empty else np.nan
                pan = float(match["pandas_value"].iloc[0]) if not match.empty else np.nan
                diff_pbi = abs(vals[col] - pbi)
                rows.append({"measure": measure, "slice": sl, "extract_sum": round(vals[col], 2),
                             "pandas_value": pan, "powerbi_value": pbi,
                             "diff_vs_powerbi": diff_pbi,
                             "status": "PASS" if diff_pbi <= TOL_CURRENCY else "FAIL"})
    return pd.DataFrame(rows)


def main():
    snap, txn, fees = load()
    expected = pandas_values(snap, txn, fees)
    pbi = pd.read_csv(PBI_VALUES, dtype={"value": str})
    pbi["slice"] = pbi["slice"].str.strip()
    pbi["measure"] = pbi["measure"].str.strip()

    recon = compare(expected, pbi)
    recon.to_csv(OUT_RECON, index=False, lineterminator="\n")

    chk = extract_check(recon)
    chk.to_csv(OUT_EXTRACT_CHECK, index=False, lineterminator="\n")

    n_pass = (recon["status"] == "PASS").sum()
    print(f"KPI reconciliation: {n_pass}/{len(recon)} PASS  -> {OUT_RECON.relative_to(HW_DIR)}")
    bad = recon[recon["status"] != "PASS"]
    if not bad.empty:
        print(bad[["measure", "slice", "powerbi_value", "pandas_value", "status"]].to_string(index=False))
    c_pass = (chk["status"] == "PASS").sum()
    print(f"Extract check:      {c_pass}/{len(chk)} PASS  -> {OUT_EXTRACT_CHECK.relative_to(HW_DIR)}")


if __name__ == "__main__":
    main()
