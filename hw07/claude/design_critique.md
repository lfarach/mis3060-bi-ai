# Design Critique with Claude (Part E)

**What I gave Claude:** screenshots of both pages (`dashboard/page1.png`, and `dashboard/page2.png` after drilling through on UHNW). The audience is Wildcat's managing director, and the question is *"Where did 2024 AUM growth come from (markets or new money), and which client segments and regions drove it?"*

**What I asked for:** a critique against the Week 11 checklist (chart choice, preattentive focus, clutter, axes, color and accessibility, layout, titles) and the top three changes.

## Claude's top three changes
1. Replace the firm-level clustered bar with a **waterfall**. Two bars in the biggest panel on the page waste space and don't show that net flows and market change add up to the total AUM change.
2. **Fix the Page 2 trend axis**: month names instead of 2, 4, 6…, and let the line zoom instead of starting at $0, which flattens it.
3. **Use one accent on the KPI row.** Net Flows and Market Change are both accent blue, so nothing stands out.

## Suggestion log

| # | Page | Claude's suggestion (Week 11 principle) | Decision | Reason |
|---|---|---|---|---|
| 1 | 1 | Swap the clustered bar for a waterfall (net flows step + market change step = total AUM change). *Chart choice: composition of a change.* | **Accept** | It's my Option A prototype, and it answers "markets or new money" in one look. I first built a clustered bar because a waterfall with two measures needs a small helper table (`Bridge Step`). Before/after below. |
| 2 | 1 | Data labels mix units: "$2,007.1M" on the bar vs. "$2.01bn" on the KPI tile. *Declutter: readable, consistent units.* | **Adapt** | The waterfall labels now use one unit (billions), like the Ending AUM tile. At that scale, net flows rounds to "$0.1bn", so the exact $77.5M is on the Net Flows tile and in the chart title. |
| 3 | 1 | Net Flows and Market Change values are both accent blue. *One accent per chart.* | **Accept** | Net flows is what the question is about, so it keeps the blue. Market Change now shows in dark gray, and still turns orange if negative. |
| 4 | 1 | The Ending AUM tile reads "$12.73bn 19.6%" with no sign or comparison label. *KPI = value + comparison + context.* | **Adapt** | Claude suggested a full Card with a reference label, but Cards don't render in Apporto. Instead I formatted AUM YoY % as "+19.6%" and renamed the column header "vs. 2023" (a table header can't be dynamic, so it's only right when 2024 is selected, which is how the report is saved). |
| 5 | 1 | Use Card visuals instead of one-row tables for the KPIs. | **Reject** | I tried Card and KPI visuals. Both stayed blank in Apporto's Power BI, even after a restart. The tables show the same numbers and keep dynamic alt text. |
| 6 | 1 | Sort the tier chart by total growth (UHNW first) instead of by net flows. *Sorting.* | **Reject** | The question is about new money, so sorting by net flows puts Retail (the only tier growing mainly from new money) on top. The insight title already calls out UHNW for market change. |
| 7 | 1 | Make a Wildcat theme JSON so colors and fonts are set in one place. | **Reject (for now)** | Good practice, but every visual already uses the same three colors and fonts, set by hand. A theme wouldn't change what the reader sees for this assignment. |
| 8 | 2 | Month axis shows 2, 4, 6… instead of month names. *Labels a reader understands.* | **Accept** | Changed the axis to `month_name`, sorted by the month number. |
| 9 | 2 | Let the line chart's y-axis zoom instead of starting at $0. *Honest axes: lines may zoom if the axis is labeled.* | **Accept** | Week 11 says bars must start at zero but lines may zoom. At $0 the UHNW line looked flat, even though it rose 19%. The axis stays labeled. |
| 10 | 2 | The Top 10 table leaves the right third of its panel empty. *Layout.* | **Adapt** | Widened the columns to fill the panel instead of shrinking the panel, so Page 2 keeps the same grid as Page 1. |
| 11 | 2 | The AUM-Weighted Alpha tile shows a stray scrollbar. *Declutter.* | **Accept** | Turned off the tile's horizontal scrolling and shortened the header, so the value and signal fit. |
| 12 | 2 | The subtitle shows tier and year but not region, so a screenshot taken with a region selected could be misread. *State the filters in force.* | **Accept** | Added the region to `Seg Subtitle` ("All regions" when none is picked). |

## One claim Claude made about my page that was wrong

Page 2 showed **"0.30% ▲ Outperforming"** for UHNW. Claude wrote both the Alpha Signal measure and the alpha calculation behind it, and the claim was wrong in two ways:

1. **The threshold.** Claude's Alpha Signal called anything above 0% "Outperforming". In Assignment 6 the rule is a ±2% band, so 0.30% (or the correct 1.41%, see point 2) is **"In line"**, not outperforming.
2. **The number.** The 0.30% came from an AUM-Weighted Alpha that averaged every monthly snapshot and included rows flagged `is_return_suspect`. The A6 definition uses the December snapshot and excludes suspect returns: UHNW = **1.41%**.

How I caught it: `scripts/01_reconcile_kpis.py` flagged Fee Yield, AUM-Weighted Alpha and Alpha Signal for UHNW as FAIL (`reports/kpi_reconciliation_run1_before_fix.csv`). I replaced the measures with my A6 definitions and re-ran the script.

The same thing explains Retail's odd 4.05% alpha. A few suspect returns were inflating it; the A6 value is 2.40%.

## Before / after (accepted change #1: firm split → waterfall)

**Before:** two bars in the biggest panel, with labels in different units from the KPI tiles.

![Before](before.png)

**After:** the waterfall builds the $2.08B AUM change from its two parts, with net flows as a visible but tiny first step.

![After](after.png)
