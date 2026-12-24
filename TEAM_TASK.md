# Jack’s assignment · Where did Rank Shift’s returns come from?

**This replaces the liquidity-test assignment.** Please build a “What drove returns?” section in the offline viewer. Open a pull request against the current main branch. If you started on the earlier version, use a fresh clone and bring over only your own work.

## Question to answer

The first paper account gained 4.15% net. The same four stocks, held long in equal weights at the start, gained 4.14%. That is a very small gap. Did several stocks and days contribute to it, or did one unusual day make the difference?

The viewer already shows daily totals for longs and shorts. Your contribution is to show **which companies generated the gains and losses, and whether the comparison holds up when each session is left out in turn**. This will let judges inspect the result rather than take our summary on faith.

## 1. Show the money by company

Run `python replay.py` and `python view.py` with Python 3.11 or newer. Open index.html. Use the existing holdings and USD valuations in sample.json and the daily totals in daily.csv. No new market data or packages are needed.

Add a small calculation module, such as `attribution.py`, and integrate it into view.py. For each pair of consecutive marks within one account and borrowing scenario:

- Use the **previous close’s signed share count** for each company. Multiply it by the change in USD price. For example, a short of 100 shares that falls by $2 earns $200 before costs.
- Split that result into long or short P&L based on the previous position. Calculate the stock and FX charge on the absolute change in shares at the new price, using the configured rates. Charge borrow only on previous shorts, using their prior USD value times the annual rate times elapsed calendar days divided by 365.
- Subtract both costs to get each company’s net dollar contribution. Show four company rows and a total with gross long P&L, gross short P&L, trading costs, borrow and net P&L. A small signed bar chart would make the biggest gains and losses easy to spot.
- For the two combined views, show separate dollar totals for each account. The accounts started with different capital. If you want to compare them in one chart, use contributions to compounded return instead. For each day, divide each company’s net P&L by prior NAV and multiply by the selected window’s compounded wealth through the preceding selected day. Sum those contributions by company. They should add up to the selected net return.

## 2. Show how much one day matters

For each selected session, temporarily omit that date from **both** the model and gaming basket. Compound the remaining daily returns separately using the product of (1 + daily return) minus 1. Subtract the basket return from the model return and show the difference in percentage points.

Add a chart or sortable table with the omitted date, both recalculated returns and the gap. Show the full result alongside it, highlight the date that changes the gap most, and count how often the model still beats the basket. Make it easy to inspect November 11.

Label this **one-day sensitivity analysis**. It measures concentration in the recorded returns. It does not simulate a new trading history. Keep all original results visible. Use the existing window and borrow selectors for both sections.

## 3. Verify and document

- Check that company totals reproduce each daily long, short, fee and borrow amount and the change in NAV within one cent. Do this for all 140 rows. Never bridge the gap between accounts.
- At 5% annual borrow, the full first account should earn **$41,451.08** net and the second **$6,951.76**. The November 4 rejection should contribute zero. The entry dates still incur fees.
- With November 11 omitted from both series, the first run should show **+1.4742%** for Rank Shift and **+2.9596%** for the basket, a gap of **−1.4854 percentage points**. The full gap is **+0.0074 points**. Keep full precision until display.
- Add a short automated check for the calculations and explain how to run it in README.md. Rebuild index.html and verify that the viewer works offline. Keep sample.json, the original replay rules and daily.csv intact.
- In the pull request, include a screenshot and a short explanation of which companies and days mattered most, and whether that conclusion changes between the two accounts. Report the actual findings even if they weaken our original interpretation.

The deliverable is a working analysis feature with reproducible numbers. We’ll review it and credit your completed work in the submission.
