# Teammate assignment · Test the basket rejection boundary

**Deliverable** — Open a pull request adding a repeatable liquidity test and a short explanation of what it proves. Start from main and use a branch such as test/volume-boundary.

## Why this matters

The November 4 rejection kept the paper account in cash. If the replay accepted that basket, it would change the holdings, borrowing costs and later returns. If it filled just the other three legs, the portfolio would take exposure the strategy never approved. The rejection is part of the investment result.

The replay already checks the recorded outcomes. It can catch a change that breaks those specific dates, but the historical orders do not exercise every boundary. A bug could pass the replay and still reject a legal order or accept an oversized short. Your tests make those cases explicit:

| Case | What the test protects against |
|---|---|
| Exactly at the limit | Using greater-than-or-equal instead of greater-than rejects an allowed order. |
| One lot above the limit | Comparing a signed short quantity to a positive limit can let an oversized short through. |
| Oversized buy | The same cap must apply to purchases. |
| Small adjustment to a large holding | The cap applies to shares traded, so use the absolute difference between the target and existing position. |
| November 4 and November 10 | One failure must cancel the whole basket without charging fees or changing holdings. A later valid basket must still fill. |

These checks give a reviewer a way to verify the execution rule without trusting the performance chart. They test the simulator's behavior under its stated assumptions. They cannot establish that a real broker would have filled the orders.

## How to implement it

1. Run `python replay.py` and `python view.py` with Python 3.11+. Open index.html and inspect the November 4 rejection. In the 5% case the proposed Sega Sammy short was 11,900 shares. The public sample rounds the 1% participation limit down to 10,300 tradable shares in 100-share lots.
2. Add `tests/test_liquidity.py` using Python's standard unittest module. Extract a small pure function from replay.py that returns the first symbol whose absolute change in shares exceeds its limit. Preserve the current symbol order and the all-or-nothing basket behavior.
3. Test a short of 10,300 shares against a 10,300 limit (allowed), a short of 10,400 (blocked), a buy above the limit, and a rebalance from −10,000 to −10,300 (only 300 shares traded). Use synthetic inputs for boundary tests.
4. Add a regression test using the first run in sample.json. Call replay(run, 5) and assert that November 4 records “Volume cap 6460.T”, zero fills and unchanged cash NAV. Check that November 10 still records four fills. Keep the original sample and reported results intact.
5. Run `python -m unittest discover -s tests` and `python replay.py`. Verify that the generated daily.csv matches the committed file. Add the test command to README.md and include your test output and a short explanation in the pull request.

**Ready for review** when all tests pass, the replay still matches all four borrowing scenarios, and the pull request explains why a short position must be checked using the absolute change in shares. Credit the contributor in the submission after the work is complete.
