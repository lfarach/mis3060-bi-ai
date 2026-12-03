# data/

| File | What it is |
|---|---|
| `source/` | The raw Wildcat CSVs (same files the Power BI model and my Assignment 6 script use). Not modified. |
| `growth_extract.csv` | Built by `scripts/00_make_extract.py`. 75 rows = 5 years × 3 client tiers × 5 regions. |

## growth_extract.csv columns

| Column | Type | Balance or flow? | Meaning |
|---|---|---|---|
| `year` | integer | dimension | Calendar year (2020–2024) |
| `client_tier` | text | dimension | `dim_client[client_tier]` (Retail, HNW, UHNW) |
| `region` | text | dimension | `dim_advisor[region]`, through the advisor on the fact row (same relationship as the Power BI model) |
| `ending_aum` | $ | **Balance** | Sum of `aum` on the December snapshot of that year. A point-in-time snapshot: **never add it across years.** |
| `ending_aum_ly` | $ | **Balance** | The same December balance one year earlier. Blank for 2020 (no prior year). Same rule: never add across years. |
| `net_flows` | $ | **Flow** | Deposits − Withdrawals summed over the calendar year (same definition as the `Net Flows` measure). Can be summed across years. |
| `market_change` | $ | **Flow** (derived) | `ending_aum − ending_aum_ly − net_flows`: the part of the year's AUM change not explained by new money. Blank for 2020. |

**Safe to add up:** any column across tiers and regions *within one year* (that's how the 2024 rows roll up to the firm total). Flows can also be added across years.

**Not safe to add up:** `ending_aum` or `ending_aum_ly` across years. Adding Dec-2023 and Dec-2024 balances counts the same money twice.

**Caveat on `market_change`:** it's a residual, not a pure investment return. Advisory fees debited from accounts, dividends and any other cash effects land in it, because `net_flows` only counts deposits and withdrawals.
