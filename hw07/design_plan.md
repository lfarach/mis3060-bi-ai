# HW7 Design Plan: Where Did 2024 Growth Come From?

## 1. Audience and question

**Audience:** Wildcat Capital's managing director, a strategic reader who wants a few KPIs, a clear comparison to last year, and the exceptions.

**Question:** Where did 2024 AUM growth come from (markets or new money), and which client segments and regions drove it?

**What the reader should conclude in 10 seconds:** AUM grew about $2.1B (+19.6%) in 2024, but almost all of that (96%) came from markets, not new clients. UHNW and the Northeast drove most of it, and only Retail is growing mainly from new money.

## 2. Wireframes

- Page 1, Growth Drivers: `design/wireframe_page1.png`
- Page 2, Segment Detail (drill-through): `design/wireframe_page2.png`

Each box on the wireframes names the visual, its fields and measures, and the question it answers. Page 1 reads left to right and top to bottom: title → filters → 4 KPIs → the firm split → the split by tier and by region. Page 2 is the "details on demand" step for one tier.

## 3. Visual choices (Week 11 framework)

| Visual | Data types | # measures | Analysis type | Why this visual |
|---|---|---|---|---|
| 4 KPI tiles (Ending AUM + YoY %, Net Flows, Market Change, Organic Growth Rate) | single values | 1 each (Ending AUM tile has 2) | Headline / comparison to last year | A strategic reader needs the four numbers first. Built as one-row tables because Card and KPI visuals rendered blank in Apporto's Power BI, even after a restart. The YoY % next to Ending AUM is the comparison to last year. |
| Firm split: net flows vs. market change | 2 measures, one period | 2 | Composition (part-to-whole of the AUM change) | A waterfall (net flows step + market change step = total AUM change) shows that the change is made of two parts. The prototype also showed the start and end balances; in Power BI I kept the two steps plus the total, so the y-axis isn't dominated by the $10B base. First build was a clustered bar; see Part E for why I switched. |
| Split by client tier | nominal (3 tiers) | 2 | Comparison with a nominal dimension | Horizontal bars, sorted, axis from zero. Bars beat pies for comparing 3 tiers × 2 measures. |
| Split by region | nominal (5 regions) | 2 | Comparison with a nominal dimension | Same chart type and colors as the tier chart, so the two read the same way. |
| Page 2 KPI tiles | single values | 6 | Headline for one segment | Same tile design as Page 1 (consistency). |
| Page 2 AUM trend | time (12 months) | 1 | Comparison over time | Line chart. Monthly within the selected year, because Keep all filters passes the year through; a by-year line would show one point. |
| Page 2 top 10 clients | nominal (client), ranked | 3 | Ranking | Table sorted by Ending AUM, with data bars (length) on AUM and a diverging blue/orange scale on alpha (polarity around 0). |

**Color:** one accent (#0072B2 blue) for net flows, the thing the question is about; gray (#A6A6A6) for market change; orange (#D55E00) only for negatives. Blue/orange is safe for red-green color blindness, and every chart has labels, so color is never the only cue.

## 4. Interaction plan

- **Slicers:** `dim_date[year]` (tiles, single select, saved on 2024, "(Blank)" filtered out) and `dim_advisor[region]` (dropdown). Both are on dimension columns, never fact columns.
- **Edited interactions:** none. I tested every visual: the year slicer should filter everything, and clicking a tier bar should cross-filter the other visuals, which is fine for exploration.
- **Drill-through:** right-click a tier bar on Page 1 → Drill through → Segment Detail. The drill-through field is `dim_client[client_tier]` with **Keep all filters ON**, so the year and region carry over. Power BI adds a back button.
- **Tooltips:** default tooltips (measure values on hover). No report-page tooltip, since the drill-through already gives the detail.

## 5. Prototypes with Claude (before Power BI)

I built `data/growth_extract.csv` with `scripts/00_make_extract.py` (75 rows, year × tier × region) and gave Claude the CSV plus `data/README.md`. Claude made three options, all available in Power BI Desktop:

| Option | File | Good at | Weak at |
|---|---|---|---|
| A. Waterfall | `design/prototypes/option_a_waterfall.png` | Shows exactly how Dec-2023 AUM became Dec-2024 AUM, a composition of the change. Readers instantly see the net flows step is tiny. | Only works for one total (the firm), not for comparing segments. |
| B. Stacked bars by tier and region | `design/prototypes/option_b_stacked_bar.png` | Comparison across a nominal dimension; bar length = total growth, so you see UHNW and the Northeast dominate. | Net flows become a sliver, so small differences in flows are hard to compare. |
| C. 100% stacked bars | `design/prototypes/option_c_100pct_stacked.png` | Composition as a share: shows Retail is the only segment where new money is ~half of growth. | Hides dollar size, so tiny Retail looks as important as huge UHNW. |

**What I built:** Option A (waterfall) for the firm-level split, because the main question is "markets or new money?" and the waterfall answers that in one look. For tier and region, I used bars with net flows and market change as separate series. Option B's stacked version hid the flow differences, and Option C hid the dollar size.

**What Claude got wrong, or what I had to check:**
- The prototypes only use the 2024 rows. I checked that none of them add `ending_aum` across years, which would double-count balances.
- Claude's first DAX for Fee Yield (fees ÷ ending AUM) and AUM-Weighted Alpha (all monthly rows, suspect returns included) didn't match my Assignment 6 definitions. My reconciliation script caught it (3 FAILs on the UHNW Page 2 cards). I switched to the A6 definitions: Fee Yield = fees ÷ average month-end AUM; alpha = the December snapshot, excluding `is_return_suspect` rows.
- Claude's Alpha Signal marked any alpha above 0% as "Outperforming", so UHNW showed "▲ Outperforming" at 0.30%. The A6 rule uses a ±2% band, which makes UHNW "In line".
- Claude's first `Market Change` returned a huge wrong number for 2020 (no prior year, so the blank LY was treated as 0). Fixed by returning blank when `Ending AUM LY` is blank.

## 6. Claude-assisted formatting measure: the dynamic Page 1 title

**What it does:** the page title states the answer for whatever year is selected, instead of a static label.

**Claude's first draft:**
```DAX
Page 1 Title =
VAR yr = SELECTEDVALUE ( dim_date[year], "All years" )
VAR f = [Net Flows]
VAR m = [Market Change]
VAR fTxt = FORMAT ( f / 1000000, "$#,0.0" ) & "M"
VAR mTxt = FORMAT ( m / 1000000, "$#,0.0" ) & "M"
RETURN IF ( ABS ( m ) >= ABS ( f ),
    "Markets, not new money, drove " & yr & " AUM growth (" & mTxt & " market change vs. " & fTxt & " net flows)",
    "New money, not markets, drove " & yr & " AUM growth (" & fTxt & " net flows vs. " & mTxt & " market change)" )
```

**My final DAX:**
```DAX
Page 1 Title =
VAR yr = SELECTEDVALUE ( dim_date[year], "All years" )
VAR f = [Net Flows]
VAR m = [Market Change]
VAR chg = [AUM Change]
VAR fTxt = IF ( ABS ( f ) >= 1000000000, FORMAT ( f / 1000000000, "$#,0.00" ) & "B", FORMAT ( f / 1000000, "$#,0.0" ) & "M" )
VAR mTxt = IF ( ABS ( m ) >= 1000000000, FORMAT ( m / 1000000000, "$#,0.00" ) & "B", FORMAT ( m / 1000000, "$#,0.0" ) & "M" )
VAR cTxt = IF ( ABS ( chg ) >= 1000000000, FORMAT ( ABS ( chg ) / 1000000000, "$#,0.00" ) & "B", FORMAT ( ABS ( chg ) / 1000000, "$#,0.0" ) & "M" )
RETURN SWITCH ( TRUE (),
    ISBLANK ( chg ), "Wildcat AUM in " & yr & ": no prior year to compare",
    chg < 0, "AUM fell " & cTxt & " in " & yr & ": market change (" & mTxt & ") outweighed net flows (" & fTxt & ")",
    ABS ( m ) >= ABS ( f ), "Markets, not new money, drove " & yr & " AUM growth (" & mTxt & " market change vs. " & fTxt & " net flows)",
    "New money, not markets, drove " & yr & " AUM growth (" & fTxt & " net flows vs. " & mTxt & " market change)" )
```

**What I changed and why:**
1. **Billions vs. millions.** The draft printed "$2,007.1M", which is hard to read next to "$77.5M". I added a B/M switch, so 2024 reads "$2.01B market change vs. $77.5M net flows".
2. **No prior year (2020).** The draft said "New money drove 2020 AUM growth… vs. $0.0M market change", which is false. There's no 2019 to compare to. Added an `ISBLANK` branch.
3. **AUM fell (2022).** The draft called a $702M *decline* "growth". Added a `chg < 0` branch: "AUM fell $702.1M in 2022: market change (−$777.7M) outweighed net flows ($75.6M)".

I tested the final version in DAX query view for 2020, 2022, 2023 and 2024 before committing it. I made the same three fixes to the chart titles (`Split Title`, `Tier Title`, `Region Title`).

**Second formatting measure, a field-value color:** `Flow Color = IF ( [Net Flows] < 0, "#D55E00", "#0072B2" )` (same for `Market Color`), applied to the KPI value font, so a negative year shows orange instead of the accent blue.
