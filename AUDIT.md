# Rank Shift | Evidence and interpretation

## What was actually tested

The research question was whether a change in game demand could be useful before the next earnings report. Steam rankings give frequent observations linked to individual products. They cannot tell us units sold, revenue, contractual economics or what the market already expected. Four listed Japanese issuers share a trading calendar and currency, but they have different business mixes. A selected nine-title panel creates selection and survivorship risk.

| Evidence | Status | Source in original workspace |
|---|---|---|
| Historical comparison, Sep 1–Oct 23, 2026 | 35 Japanese sessions. Simple demand innovation +4.37% net USD, price-only +0.15%, demand-only and demand-plus-price +1.22% each, monthly long-only gaming basket +7.90%. Inspected before selection. | outputs/gaming-equity-v4/README.md and work/v4/protocol.json |
| Guidance model | Refit ridge on matured quarterly outcomes. Seven historical comparisons, one issuer. Guidance midpoint MAE ¥8.199bn vs ¥6.439bn adjusted, 21.47% lower. | work/v4/guidance_model.py, sources/nexon_releases.json, results/guidance_model_results.json |
| Early game sales and profit gate | Day-3 and day-7 training blocked by zero verified matching observations against 200 training and 30 calibration titles per age. Profit gate requires dated expectations and economic participation. Neither generated orders. | work/v4/early_model.py, protocol.json and V4 README |
| Forward paper portfolios | Precommitted quantities, simulated closes, public valuation data, no brokerage or live return. | work/forward_ops and work/forward_phase_two_smaller, each with audit and borrow1/3/5/10 ledger.sqlite |
| Per-position holding periods | Discussed for a future study. The tested system used weekly opportunities and held through missed decisions. | work/forward_ops/engine/lab.py, decide and mark |

The ridge model learns historical operating-profit forecast errors divided by forecast revenue. It uses an intercept and penalized issuer and fiscal-quarter indicators with penalty 4. The forecast adds the estimated error back to the midpoint. Training requires eight or more prior outcomes deemed available by the guidance date. Availability is assumed from the day after publication. Revised vintages, including 2023 Q2, have unresolved timing. The seven errors are dependent and the single issuer limits generalization. No AI-on versus AI-off portfolio test exists.

## Registration and changes

The first operational registration was October 24 at 05:21:35 UTC. Source access and original benchmark accounting changed before the first prospective fills. The original account stopped after 20 post-anchor sessions. The user then requested 20 sessions with actual exposure. outputs/invested-session-checkpoint.json recorded nine qualifying dates, leaving 11. This was a post hoc change in reporting scope after observing November. It did not erase the cash days.

work/forward_ops/phase_two_smaller.py registered a new account on December 2 at 06:17:28 UTC with $500,000 instead of $1 million, refreshed title evidence, a December 25 end date and an 11-invested-session checkpoint. The smaller notional changes the chance of passing volume limits. The second account was flat at inception. There was no capital transfer or market exposure modeled between runs. The original engine configuration specified a longer 60-session and 12-week review threshold. This checkpoint falls short of that threshold.

The SHA-256 of work/forward_ops/engine/lab.py matched both registrations and all eight account chains. The digest was d1d93579c3b85865a9bd5969f45f842eeb67070f6f58b0fe33b54c0fea643690. The scoring formula, lot sizing, volume and exposure limits, fee schedule and borrow grid match across phases. No within-run score tuning was found. Operational changes, manual recovery and the new capital base prevent claiming an uninterrupted unattended test. The earlier inspected backtest informed rule selection.

## Trace a decision

In work/forward_phase_two_smaller/borrow5/ledger.sqlite, inspect decision:2026-12-07 and the December 8 mark. The decision links to the ranking blob beginning 43aedf1975bd and the market blob beginning 7628b0bf4402. The rank receipt was 05:30:14 UTC, before the 06:00 cutoff. The decision was logged at 06:00:02 UTC. The latest chart was December 6. Three malformed dates were excluded from the source history. The public sample contains issuer-level intensities for the 29 accepted charts.

| Issuer | Dec 6 intensity | Prior mean | Score | Dec 4 JPY close | Target shares | Dec 8 JPY fill |
|---|---:|---:|---:|---:|---:|---:|
| Capcom | .885 | .060 | +.825 | 4,359 | +4,600 | 4,240 |
| Bandai Namco | 0 | .003036 | −.003036 | 7,135 | +2,800 | 7,031 |
| Sega Sammy | 0 | .122321 | −.122321 | 3,278 | −6,100 | 3,169 |
| Nexon | 0 | .172500 | −.172500 | 3,236 | −6,200 | 3,272 |

Capcom's ranks were 15 and 10. Their scores were .86 and .91. The 28-chart mean was .06. Bandai Namco ranked second despite a negative score because the rule is relative. Capcom's raw quantity was $125,000 × 160.835 JPY/USD ÷ ¥4,359, rounded down to 4,600 shares. The FX reference was dated December 3. The prior stock snapshot was received December 6. The December 8 simulated close used 160.66 JPY/USD and generated $833.90 of modeled costs. No future fill price entered sizing.

## Decision and valuation history

| Decision | Outcome at 5% borrow |
|---|---|
| Oct 26 | Late window, recorded abstention |
| Nov 2 | Nov 4 basket rejected. Sega's 11,900 shares exceeded 10,325 allowed. Mark recovered Nov 5. |
| Nov 9 | Nov 10 opened four positions, short Capcom and Sega, long Bandai Namco and Nexon |
| Nov 16 | Nov 17 adjusted four positions, same sides |
| Nov 24 | Late window, recorded abstention |
| Dec 7 | Dec 8 opened four positions in the new account |
| Dec 14 and 21 | No decision event in the second account. The Dec 7 holdings remained. |

There were 12 synthetic security fills across three executed baskets and one whole-basket rejection. The 12 include four adjustments. Counting a complete exit from a name as a closed trade gives zero. No closed-trade win rate is available. Both endpoints show open holdings. A missed decision is different from a recorded abstention.

Seven of 20 first-run marks and seven of 15 second-run marks were recorded on later UTC dates. The anchors are excluded from these counts. December 22 and 23 arrived December 24. See sample.json marks[].recorded and the audit ledgers. All four basket decisions used pre-cutoff inputs. Receipt checks reduce look-ahead risk but do not establish original publication vintages, unbiased universe selection or executable fills.

## Performance checks

The [README](README.md) reports separately funded results. Net ending values were $1,041,451.08 and $506,951.76. The invested-only comparison compounds nine November and eleven December returns. Including entries gives +5.59% net versus +0.35% for the Treasury bill proxy and +2.13% for the gaming basket.

The two current references were calculated after the test. The earlier SPY comparison was retired because republication rights were unclear. The original ledger and historical protocol remain intact. The cash proxy uses prior-date Board of Governors H.15 [DTB4WK rates via FRED](https://fred.stlouisfed.org/series/DTB4WK). The equity reference holds the same four issuers equally weighted at each anchor. Its exposure is long-only, so differences reflect market exposure as well as stock selection. During the first run, net performance was only 0.0074 percentage points above this basket. The second run beat it by 1.6601 points. The 20-session comparison excludes both opening charges and omits cash days.

| Run | Gross long P&L | Gross short P&L | Execution | Borrow | Net P&L |
|---|---:|---:|---:|---:|---:|
| Oct–Nov | $26,061.53 | $18,197.78 | $1,830.08 | $978.14 | $41,451.08 |
| Dec | $13,293.97 | −$4,992.67 | $833.90 | $515.64 | $6,951.76 |

Side P&L is prior shares times the change in USD price. Costs are shown separately. Rounding can cause a cent difference. The two capital bases should not be summed into a single investment return. The best single day was Nov 11 at +2.6321% net against +1.1442% for the gaming basket. The worst was Dec 9 at −0.7185% against +4.4730% for the gaming basket. That day long positions gained $9,179.04 and shorts lost $12,731.93 before borrow. A relative ranking does not guarantee downside protection.

The invested-only annualized Sharpe is 5.79 using 20 daily net observations, zero risk-free return, arithmetic mean divided by sample standard deviation and multiplied by √252. This is a conditional descriptive statistic. It omits entries and cash, spans two accounts and assumes daily scaling despite overlapping holdings. It is unsuitable as a headline or annual forecast. Drawdown uses the deepest decline from a running peak starting at wealth 1. Excess return is an arithmetic difference in compounded returns, not regression alpha.

## Reproduction trail

extract.py is a local-only tool requiring the original workspace layout. It checks event links, hashes, timestamps, all referenced input blobs and registered code. The local version writes the original sample.json, copies the earnings inputs and model and omits credentials, original SQLite files and full provider histories. replay.py independently recalculates decisions and P&L for the observed paths. daily.csv contains 140 rows across the four scenarios. The public version uses a reduced set of derived observations. The public sample cannot independently prove the original receipts. An external timestamped commitment and independent corporate-action verification would strengthen that evidence.
