# HW7: Where Did 2024 Growth Come From? (MIS3060)

A two-page Power BI report for Wildcat Capital's managing director, answering: **did 2024 AUM growth come from markets or new money, and which client tiers and regions drove it?**

**Short answer:** AUM grew $2.08B (+19.6%), but $2.01B of it was market change and only $77.5M was net new money. UHNW and the Northeast drove most of it; Retail is the only tier growing mainly from new money.

## Folder structure

```
hw07/
├── README.md                  this file
├── design_plan.md             Part A (+ item 6: formatting measure)
├── executive_summary.md       Part F, with audit table
├── design/
│   ├── wireframe_page1.png
│   ├── wireframe_page2.png
│   └── prototypes/            Claude's 3 visual options (A waterfall, B stacked, C 100% stacked)
├── scripts/
│   ├── 00_make_extract.py     builds data/growth_extract.csv from the source CSVs
│   ├── 01_reconcile_kpis.py   Power BI vs. pandas reconciliation + extract check
│   └── make_prototypes.py     renders the prototype and wireframe images
├── data/
│   ├── README.md              column dictionary (balance vs. flow)
│   ├── growth_extract.csv     75 rows: year × tier × region
│   └── source/                raw Wildcat CSVs (same files as Assignment 6)
├── dashboard/
│   ├── hw07.pbix
│   ├── page1.png              Growth Drivers, 2024 selected, filter state visible
│   └── page2.png              Segment Detail after drilling through on UHNW
├── reports/
│   ├── powerbi_values.csv     values read from Power BI (DAX query view)
│   ├── kpi_reconciliation.csv
│   ├── kpi_reconciliation_run1_before_fix.csv   first run (3 FAILs, see below)
│   └── extract_check.csv
└── claude/
    ├── design_critique.md     Part E
    ├── before.png
    └── after.png
```

## How to run

data/source/ is not in the repo (the root .gitignore excludes raw CSVs). To run the scripts, copy the Wildcat source CSVs (fact_portfolio_snapshot, fact_transactions, fact_fees, dim_client, dim_advisor, dim_date) into data/source/.

From the `hw07/` folder (Python 3 with pandas; matplotlib is only needed for the prototypes):

```bash
python scripts/00_make_extract.py      # writes data/growth_extract.csv (75 rows)
python scripts/01_reconcile_kpis.py    # writes reports/kpi_reconciliation.csv and reports/extract_check.csv
python scripts/make_prototypes.py      # optional: redraws design/prototypes and wireframes
```

`powerbi_values.csv` uses the same `measure, slice, value` format as Assignment 6. I filled it from DAX queries in Power BI's DAX query view, with numbers wrapped in `FORMAT(…, "General Number")` so they weren't rounded.

## Verification (Part D)

### KPI reconciliation (`reports/kpi_reconciliation.csv`)

43 checks for 2024: every Page 1 card at firm level, net flows / market change / ending AUM / ending AUM LY for **each tier and each region**, and the Page 2 cards for **UHNW**. Tolerance: $0.01 for dollar amounts, exact for counts and text, relative 1e-6 for ratios.

- **Run 1: 40/43 PASS.** Fee Yield (bps), AUM-Weighted Alpha and Alpha Signal for UHNW failed. Power BI had Claude's first versions of those measures, which didn't match my Assignment 6 definitions (fees ÷ *average month-end* AUM; alpha on the *December* snapshot *excluding* `is_return_suspect` rows; ±2% band for the signal). Saved as `kpi_reconciliation_run1_before_fix.csv`.
- **Run 2 (after replacing the 3 measures in Power BI with the A6 versions): 43/43 PASS.** UHNW now reads Fee Yield 36.1 bps, AUM-Weighted Alpha 1.41%, Alpha Signal "● In line", matching pandas exactly.

### Extract check (`reports/extract_check.csv`)

I summed the 2024 rows of `data/growth_extract.csv` to each tier and each region, then compared them with the tier and region rows in the reconciliation, for Net Flows, Market Change, Ending AUM and Ending AUM LY.
**Result: 32/32 PASS.** Every difference is under $0.01. The extract also sums to the firm totals: $12,729,572,078.86 ending AUM, $77,513,055.26 net flows, $2,007,087,286.60 market change.

### Claude Code review of the scripts

Claude Code reviewed both scripts against the Power BI measure definitions. Numbers below are the items in its review. After the fixes, both scripts still give 43/43 PASS and 32/32 PASS, and all three output files are byte-identical to before.

| Script | What Claude Code flagged | What I changed |
|---|---|---|
| `00_make_extract.py` | **#3** Ending AUM uses `month == 12`, not the latest snapshot date in the year, so a partial year with no December would be silently dropped. **#5** Snapshots are dated the 1st of the month, so "December snapshot" means the Dec 1 balance. **#6** Net Flows includes post-departure transactions. **#10** Rows are rounded to the cent before they're added up, so the firm totals in the printout can drift by a few cents. **Line endings:** re-running on Windows wrote CRLF, so git showed unchanged files as modified. | **Line endings:** added `lineterminator="\n"` to `to_csv`. **#3:** No change: every year has a December snapshot, and 01's latest-date rule matches Power BI's LASTNONBLANK. **#5, #6:** No change: Power BI does the same. **#10:** No change: not an issue with this data. |
| `01_reconcile_kpis.py` | **#1** No check for rows without a tier or region after the merge (00 has one), so those rows would drop out of tier and region slices without a warning. **#2** If AUM-Weighted Alpha is NaN (no value), Alpha Signal shows "● In line". **#3** Uses the latest snapshot date in each slice, which differs from 00's December rule. **#4** `is_return_suspect == 0` also drops rows where the flag is blank. **#5** "Average month-end AUM" is really an average of 1st-of-month balances. **#6** Post-departure transactions are counted in Net Flows. **#7** Fee Yield averages over only the months a slice has. **#8** An alpha of exactly ±2% counts as "In line". **#9** `extract_check` skips the firm-level slice, reports a missing row as FAIL, and doesn't check whether the extract is up to date. **Clarity:** the docstring listed Ending AUM as a Page 2 card, `pd_` was easy to confuse with `pd`, and the line endings were CRLF. | **#1:** added an assert that no snapshot, transaction or fee row is missing a tier or region. **#2:** Alpha Signal is now blank (`""`) when alpha is NaN. **Clarity:** fixed the docstring to match the `page2` list, renamed `pd_` to `pandas_val`, added `lineterminator="\n"` to both `to_csv` calls. **#3:** No change: every year has a December snapshot, and 01's latest-date rule matches Power BI's LASTNONBLANK. **#4:** No change: Power BI filters `is_return_suspect = 0`, so `== 0` matches. **#5, #6:** No change: Power BI does the same. **#7, #9:** No change: not an issue with this data. **#8:** No change: the DAX also uses > and <. |

### Filter audit

**Page 1: Growth Drivers**

| Level | Filter / setting | Changes a number silently? |
|---|---|---|
| Visual (Year slicer) | `dim_date[year]` is not blank, which only hides the "(Blank)" tile | No. It removes an empty option; it doesn't filter other visuals. |
| Slicer selection | Year = 2024 (visible on the page) | No. It's visible and named in every dynamic title. |
| Slicer selection | Region = All (visible) | No. |
| Visual (all other visuals) | Only their own fields, set to "is (All)" | No. |
| Page | none | n/a |
| Edited interactions | none. Tested by switching the year: every visual updates. | No. |

**Page 2: Segment Detail**

| Level | Filter / setting | Changes a number silently? |
|---|---|---|
| Drill-through (page) | `dim_client[client_tier]`, Keep all filters ON (year and region carry over) | No. The tier, year and region are stated in the subtitle. |
| Visual (Top 10 table) | Client Name: Top N 10 by Ending AUM | No. It's the purpose of the table, and its title says "top 10". Note: 2,443 of 2,500 client names are unique, so two clients with the same name would merge into one row. That doesn't affect the current top 10. |
| Visual (others) | none | n/a |
| Page (other) | none | n/a |
| Edited interactions | none | n/a |

**Report level:** none.

## Notes

- **Starting file:** ICE12.pbix shows a "file was saved in a newer version of Power BI" warning in Apporto. It's only a refresh warning; the file opens and works. I never refreshed the model.
- **KPI tiles are one-row tables:** Card and KPI visuals rendered blank in Apporto's Power BI Desktop, even after a restart.
- **`hw07.pbix` is about 22 MB**, well under GitHub's 100 MB limit.
- **Snapshot dates:** Snapshots are dated the 1st of each month, so "Ending AUM" is the December 1 balance, same as Power BI.
- **Post-departure transactions:** The data has 2,410 post-departure transactions. The 516 of them that are deposits (278) or withdrawals (238) are included in Net Flows; Power BI includes them too.
- **Suspect returns:** The suspect-return filter matters: suspect rows have alpha up to 7,134%, while clean rows stay within ±50%.
