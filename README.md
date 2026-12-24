# Rank Shift | Gaming equity research

Can changes in Steam rankings help explain the relative performance of four Japanese game publishers? Explore a paper portfolio and a separate machine-learning experiment on Nexon earnings guidance. Educational research only.

## Run locally

Open **index.html** in a browser. Choose a window and annual borrow assumption, then expand the daily table. The viewer uses saved results and works offline.

To reproduce the calculations, use Python 3.11+ in this directory. The portfolio requires only the standard library. Use a clean virtual environment for the optional earnings experiment.

```text
python replay.py
python view.py


```

The first command checks the saved scores, targets, holdings, account values and both benchmarks for each scenario and writes daily.csv. The second rebuilds index.html. With local earnings inputs, the last command writes results/guidance_model_results.json and results/issuer_quarter_panel.csv. Tested with Python 3.12 and NumPy 2.3.5. No accounts, keys, network feeds or scheduler required. The replay evaluates recorded decisions, including the rejection. It does not simulate hypothetical signals on missing dates or operate the original live collection pipeline.

## Expected output

| Window | Sessions | Gross | Net | T-bills | Net vs bills | Gaming basket | Net vs basket | Max drawdown |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Oct 23 anchor–Nov 24 | 20 | +4.44% | +4.15% | +0.35% | +3.79 pp | +4.14% | +0.01 pp | −0.80% |
| Dec 2 anchor–Dec 23 | 15 | +1.66% | +1.39% | +0.24% | +1.15 pp | −0.27% | +1.66 pp | −0.88% |
| Invested days only | 20 | +6.17% | +5.96% | +0.33% | +5.63 pp | +4.57% | +1.38 pp | −0.80% |
| Invested days plus both entries | 22 | +6.17% | +5.59% | +0.35% | +5.24 pp | +2.13% | +3.47 pp | −0.88% |

The full runs start with $1m and $500k of separate virtual capital. Combined views compound selected daily returns across both runs, omitting the gap. The 20-day view requires positions at the prior close and leaves out both opening costs. Use the full runs to assess the whole process. Ending holdings are marked open. There is no assumed sale at the endpoint.

## Data and configuration

- sample.json contains the two registered configurations, nine-title mappings, four 29-chart issuer intensity histories, decision receipts, daily market observations and account checks. The sample includes derived issuer intensities, USD valuations per share and whole-lot participation limits. The replay begins at issuer intensity. Raw charts, provider price tables and release extracts are excluded. The full source files and original databases are outside this package.
- [Steam Top Sellers archive](https://github.com/SantiagoRR2004/Steam-TopSellers) supplies the ranking snapshots. The watchlist records publisher and product evidence with URLs. These are exposure proxies, not estimates of ownership or profit share.
- [Yahoo Japan](https://finance.yahoo.co.jp/quote/9697.T/history) raw closes and volumes, Yahoo chart events, [Bank of Japan](https://www.boj.or.jp/en/statistics/market/forex/fxdaily/index.htm) prior-date indicative FX midpoints support valuation. Provider action checks found no recorded dividends or splits in this sample. Independent exchange reconciliation is incomplete.
- **Cash proxy.** Board of Governors of the Federal Reserve System (US), 4-Week Treasury Bill Secondary Market Rate, Discount Basis [DTB4WK], retrieved December 24, 2026 from [FRED, Federal Reserve Bank of St. Louis](https://fred.stlouisfed.org/series/DTB4WK). The series is tagged Public Domain: Citation Requested. See the [Board’s reuse policy](https://www.federalreserve.gov/disclaimer.htm) and [rate table](https://fred.stlouisfed.org/data/DTB4WK). treasury.json records the applicable observations. Use the latest nonmissing US rate dated strictly before the starting Japanese mark. With annual discount rate d as a decimal, a 28-day bill costs 1 − 28d/360 per dollar of face value. Accrue n days of discount as nd/(360 − 28d). This is a cash proxy, not a realized bond return.
- **Gaming basket.** At each account anchor, allocate 25% to each of the four stocks and hold fractional shares. Value the basket at the same USD marks as the strategy. The daily return is the ratio of consecutive basket values minus one. It is gross of fees. Both references were added after the experiment, replacing the earlier SPY comparison. Neither measures S&P 500 performance. Excess returns use unrounded values. The first full run beat the basket by only 0.74 basis points.
- The separate earnings experiment requires a local sources/nexon_releases.json file. See the input specification below. protocol.json specifies the historical ridge experiment. NumPy solves the regularized regression. Seven matured evaluations from 2024 Q4 through 2026 Q2 yield MAE of ¥8.199bn for midpoint guidance and ¥6.439bn after adjustment. The 2026 Q3 prediction lacks an outcome and is excluded. Original publication vintages are unverified.

## Calculation

For each title, use (101 − rank) / 100, or zero outside the chart. Average across all mapped titles per issuer. Subtract the mean of the preceding 28 accepted chart observations from the latest. Buy the highest two scores and short the lowest two in simulation. Ties follow the registered symbol order.

The original engine accepted the first Japanese session of the ISO week at 06:00–06:05 UTC. It sized ±25% of prior NAV at prior closes converted to USD, truncating toward zero in 100-share lots. The next Japanese close supplied synthetic fills. A leg over 1% of daily volume rejected the basket. Absolute net, gross and single-name limits at execution were 5%, 105% and 30%. The replay checks observed baskets and does not implement a general-purpose trading engine.

Daily gross is the change in USD value of prior holdings divided by prior NAV. Net subtracts 15 bp stock and 2 bp FX costs on traded notional plus annual borrow of 1%, 3%, 5% or 10% on prior short value using elapsed calendar days / 365. No separate observed slippage, borrow inventory, financing interest or tax model. The terminal marks include no exit costs. Results can differ across scenarios because NAV affects lot rounding.

## Evidence and limits

The local extraction verified ten hash-linked chains and source blob hashes, and matched the registered engine digest in both runs. The public sample supports replay, not independent verification of source publication times or proof against a complete ledger rewrite. The first run had a volume rejection and late marks. The second had no recorded December 14 or 21 decision. No replacement signals were inserted. December 22 and 23 were marked on December 24.

Four selected issuers, three filled baskets and a short observation period cannot establish persistent alpha. A title may rank highly because of a discount or a launch. A publisher may earn little of the proceeds. Short positions can lose money and may be unavailable. Check current data, issuer economics, liquidity and costs independently before drawing conclusions.

## Optional earnings reproduction

Install requirements.txt and run python guidance_model.py after supplying your own local sources/nexon_releases.json. Use an array of Nexon quarterly release records in chronological order from 2022 Q3 through 2026 Q2. Each record has period and next_period (e.g. 2022Q3), published (ISO date), url, next_rev_bn and next_op_bn (low and high in billions of yen), revenue_bn and op_bn (actuals). The public repository includes the code and aggregate comparison. The saved paper portfolio runs independently of these inputs.
