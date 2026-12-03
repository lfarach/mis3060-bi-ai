# Executive Summary: Where Did 2024 Growth Come From?

Wildcat's AUM grew by $2.08 billion in 2024, going from $10.64B to $12.73B (+19.6%). That sounds like a great year, but almost all of it came from the market, not from new money. Market change added $2.01B, while net flows (deposits minus withdrawals) only added $77.5M, which is about 4% of the growth. Organic growth was just 0.73%.

Most of the growth came from UHNW clients. They had $1.57B of market change, 78% of the firm's total, but only $8.1M in new money. Retail is the one exception. It's the only tier where net flows ($44.2M) were bigger than market change ($41.5M), which works out to about 9.9% organic growth. By region, the Northeast added the most ($703.1M from markets and $32.2M from flows), but every region got at least 95% of its growth from the market.

Basically, 2024 was a good market year, not a good sales year. If the market slows down, Wildcat's growth slows down with it, so the bigger opportunity is bringing in new money, especially from UHNW clients.

One limitation: Market Change is just whatever net flows don't explain, so it also picks up advisory fees and dividends. It's not a pure investment return.

*(199 words)*

## Audit table

All values are for 2024 and come from `reports/kpi_reconciliation.csv` (Power BI value vs. pandas, PASS within tolerance). Derived numbers show the arithmetic.

| # | Number / claim in the summary | Measure(s) | Reconciliation row(s) | Status |
|---|---|---|---|---|
| 1 | AUM grew $2.08B, from $10.64B to $12.73B | Ending AUM, Ending AUM LY | `Ending AUM / Year 2024` = 12,729,572,078.86; `Ending AUM LY / Year 2024` = 10,644,971,737.00; difference = 2,084,600,341.86 | Correct |
| 2 | +19.6% | AUM YoY % | `AUM YoY % / Year 2024` = 0.19583 | Correct |
| 3 | Market change added $2.01B | Market Change | `Market Change / Year 2024` = 2,007,087,286.60 | Correct |
| 4 | Net flows added $77.5M, about 4% of the increase | Net Flows | `Net Flows / Year 2024` = 77,513,055.26; 77.5M ÷ 2,084.6M = 3.7% | Correct |
| 5 | Organic growth 0.73% | Organic Growth Rate | `Organic Growth Rate / Year 2024` = 0.00728 | Correct |
| 6 | UHNW: $1.57B market change, 78% of firm total, $8.1M net flows | Market Change, Net Flows | `Market Change / Tier 2024 UHNW` = 1,572,474,887.34; ÷ 2,007,087,286.60 = 78.3%; `Net Flows / Tier 2024 UHNW` = 8,101,601.39 | Correct |
| 7 | Retail is the only tier where net flows ($44.2M) beat market change ($41.5M) | Net Flows, Market Change | `Tier 2024 Retail`: 44,184,047.61 vs. 41,472,801.61. HNW (25.2M vs. 393.1M) and UHNW (8.1M vs. 1,572.5M) are the other way around | Correct |
| 8 | Retail organic growth about 9.9% | Net Flows ÷ Ending AUM LY (= Organic Growth Rate) | `Net Flows / Tier 2024 Retail` ÷ `Ending AUM LY / Tier 2024 Retail` = 44,184,047.61 ÷ 447,795,648.67 = 9.87% | Correct |
| 9 | Northeast added the most ($703.1M market, $32.2M flows) | Market Change, Net Flows | `Region 2024 Northeast`: 703,081,496.10 and 32,200,393.44, both the highest of the 5 regions | Correct |
| 10 | Every region got at least 95% of its growth from markets | Market Change, Net Flows | Market ÷ (market + flows): Northeast 95.6%, Mid-Atlantic 96.4%, Southeast 96.6%, Midwest 97.0%, West 97.3% (all `Region 2024 *` rows) | Correct |
| 11 | "Not a strong sales year": flows are about 4% of growth | Net Flows, Market Change | Same as rows 3–4 | Correct (interpretation) |
| 12 | Limitation: Market Change includes advisory fees and dividends | Market Change definition | `Net Flows` counts only Deposit and Withdrawal transactions; fees and dividends are other `txn_type` values, so their effect lands in Market Change | Correct (stated limitation) |

**Edits from Claude's draft:** I had Claude reword the summary in a more casual voice (shorter sentences, plainer words like "basically" and "sounds like a great year"), then checked every number against the audit table. No numbers changed.
