"""
00_make_extract.py  -  HW7 growth extract (MIS3060)

Builds data/growth_extract.csv from the raw Wildcat source CSVs (NOT from Power BI).

Grain: one row per year x client tier x region  (5 years x 3 tiers x 5 regions = 75 rows)

Columns
  year, client_tier, region
  ending_aum     BALANCE  sum of aum on the December snapshot of that year
  ending_aum_ly  BALANCE  the same balance one year earlier (blank for the first year)
  net_flows      FLOW     Deposits - Withdrawals summed over the calendar year
  market_change  FLOW     ending_aum - ending_aum_ly - net_flows (blank for the first year)

Region rule (same as the Power BI model):
  - AUM goes to the region of the advisor on the snapshot row
    (fact_portfolio_snapshot[advisor_id] -> dim_advisor[region])
  - Flows go to the region of the advisor on the transaction row
    (fact_transactions[advisor_id] -> dim_advisor[region])
  Tier always comes from dim_client[client_tier] via client_id.

Run from the hw07 folder:
    python scripts/00_make_extract.py
"""

from pathlib import Path
import itertools

import pandas as pd

HW_DIR = Path(__file__).resolve().parent.parent
SRC = HW_DIR / "data" / "source"          # raw CSVs (same files as Assignment 6)
OUT = HW_DIR / "data" / "growth_extract.csv"


def load_sources():
    snap = pd.read_csv(SRC / "fact_portfolio_snapshot.csv", parse_dates=["snapshot_date"])
    txn = pd.read_csv(SRC / "fact_transactions.csv", parse_dates=["txn_date"])
    client = pd.read_csv(SRC / "dim_client.csv", usecols=["client_id", "client_tier"])
    advisor = pd.read_csv(SRC / "dim_advisor.csv", usecols=["advisor_id", "region"])
    return snap, txn, client, advisor


def add_tier_region(df, client, advisor):
    """Attach client_tier (via client_id) and region (via the row's own advisor_id)."""
    out = df.merge(client, on="client_id", how="left", validate="many_to_one")
    out = out.merge(advisor, on="advisor_id", how="left", validate="many_to_one")
    missing = out[["client_tier", "region"]].isna().any(axis=1).sum()
    assert missing == 0, f"{missing} rows could not be matched to a tier or region"
    return out


def main():
    snap, txn, client, advisor = load_sources()
    snap = add_tier_region(snap, client, advisor)
    txn = add_tier_region(txn, client, advisor)

    # --- Ending AUM: December snapshot of each year (a balance, never summed across months)
    snap["year"] = snap["snapshot_date"].dt.year
    dec = snap[snap["snapshot_date"].dt.month == 12]
    # sanity: exactly one December snapshot date per year
    assert dec.groupby("year")["snapshot_date"].nunique().eq(1).all()
    ending = (dec.groupby(["year", "client_tier", "region"])["aum"]
                 .sum().rename("ending_aum"))

    # --- Net flows: Deposits - Withdrawals over the calendar year (same as the Net Flows measure)
    # amounts are stored as positive numbers; direction comes from txn_type
    txn["year"] = txn["txn_date"].dt.year
    txn["signed"] = 0.0
    txn.loc[txn["txn_type"] == "Deposit", "signed"] = txn["amount"]
    txn.loc[txn["txn_type"] == "Withdrawal", "signed"] = -txn["amount"]
    flows = (txn.groupby(["year", "client_tier", "region"])["signed"]
                .sum().rename("net_flows"))

    # --- Full 75-row grid so every year x tier x region appears even with no activity
    years = sorted(dec["year"].unique())
    tiers = sorted(client["client_tier"].unique())
    regions = sorted(advisor["region"].unique())
    grid = pd.DataFrame(list(itertools.product(years, tiers, regions)),
                        columns=["year", "client_tier", "region"])

    ext = (grid.merge(ending.reset_index(), how="left")
               .merge(flows.reset_index(), how="left"))
    ext[["ending_aum", "net_flows"]] = ext[["ending_aum", "net_flows"]].fillna(0.0)

    # --- Prior-year balance: shift each tier x region series by one year
    ext = ext.sort_values(["client_tier", "region", "year"]).reset_index(drop=True)
    prev = ext[["year", "client_tier", "region", "ending_aum"]].copy()
    prev["year"] = prev["year"] + 1
    prev = prev.rename(columns={"ending_aum": "ending_aum_ly"})
    ext = ext.merge(prev, on=["year", "client_tier", "region"], how="left")
    # first year has no prior year -> ending_aum_ly stays blank (NaN), row is kept

    ext["market_change"] = ext["ending_aum"] - ext["ending_aum_ly"] - ext["net_flows"]

    ext = ext[["year", "client_tier", "region", "ending_aum", "ending_aum_ly",
               "net_flows", "market_change"]].sort_values(["year", "client_tier", "region"])
    ext[["ending_aum", "ending_aum_ly", "net_flows", "market_change"]] = \
        ext[["ending_aum", "ending_aum_ly", "net_flows", "market_change"]].round(2)

    assert len(ext) == 75, f"expected 75 rows, got {len(ext)}"
    assert ext.loc[ext["year"] == years[0], "ending_aum_ly"].isna().all()

    ext.to_csv(OUT, index=False, lineterminator="\n")

    # quick printout of the 2024 firm totals so you can eyeball them against Power BI
    y = ext[ext["year"] == 2024]
    print(f"Wrote {OUT.relative_to(HW_DIR)} ({len(ext)} rows)")
    print("2024 firm totals (sum of 15 rows for ONE year - fine for a single year, "
          "never add balances across years):")
    for col in ["ending_aum", "ending_aum_ly", "net_flows", "market_change"]:
        print(f"  {col:<14} {y[col].sum():>20,.2f}")


if __name__ == "__main__":
    main()
