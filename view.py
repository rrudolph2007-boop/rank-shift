"""Build the offline interactive report from replay outputs."""
from pathlib import Path
import csv, json, math

ROOT = Path(__file__).resolve().parent

def build():
    runs = json.loads((ROOT/'sample.json').read_text(encoding='utf8'))
    rows = list(csv.DictReader((ROOT/'daily.csv').open(encoding='utf8')))
    decision = next(d for d in runs[1]['decisions'] if d.get('chart'))
    title_names = ['Capcom','Sega Sammy','Bandai Namco','Nexon']
    symbols = runs[1]['config']['symbols']
    last = list(decision['chart'].values())[-1]
    scores = []
    for s,name in zip(symbols,title_names):
        def intensity(row):
            return row[s]
        mean = sum(intensity(row) for row in list(decision['chart'].values())[:-1])/28
        shares = next(o['target_shares'] for o in runs[1]['cases']['5']['orders'][decision['date']] if o['symbol']==s)
        scores.append(f'<tr><th>{name}</th><td>{intensity(last):.4f}</td><td>{mean:.4f}</td><td>{decision["scores"][s]:+.4f}</td><td>{shares:+,}</td></tr>')
    parts = []
    for rate in ('1','3','5','10'):
        days = [r for r in rows if r['rate']==rate]
        for scope in ('November run','December run','Invested only','Including entries'):
            selected = {'November run':days[:20],'December run':days[20:],
                        'Invested only':[r for r in days if r['invested']=='True'],
                        'Including entries':[r for r in days if r['invested']=='True' or int(r['fills'])]}[scope]
            def compound(key):
                return math.prod(1+float(r[key]) for r in selected)-1
            gross,net,tbill,gaming = map(compound,('gross','net','treasury','gaming'))
            daily = ''.join(f'<tr><th>{r["date"]}</th><td>{float(r["gross"]):+.2%}</td><td>{float(r["net"]):+.2%}</td><td>{float(r["treasury"]):+.3%}</td><td>{float(r["gaming"]):+.2%}</td><td>{float(r["long_usd"]):+,.0f}</td><td>{float(r["short_usd"]):+,.0f}</td><td>{int(r["fills"])}</td></tr>' for r in selected)
            parts.append(f"""<section data-rate="{rate}" data-scope="{scope}" hidden>
            <h3>{scope} · {len(selected)} sessions</h3>
            <table><tr><th>Gross</th><th>Net</th><th>4-week bills</th><th>Net − bills</th><th>Gaming basket</th><th>Net − basket</th></tr>
            <tr><td>{gross:+.2%}</td><td>{net:+.2%}</td><td>{tbill:+.2%}</td><td>{100*(net-tbill):+.2f} pp</td><td>{gaming:+.2%}</td><td>{100*(net-gaming):+.2f} pp</td></tr></table>
            <details><summary>Daily returns and gross P&amp;L in USD</summary><table>
            <tr><th>Session</th><th>Gross</th><th>Net</th><th>Bills</th><th>Basket</th><th>Long</th><th>Short</th><th>Fills</th></tr>{daily}</table></details></section>""")
    page = """<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
    <title>Rank Shift | Gaming equity research</title>
    <style>body{background:#f5f6f2;color:#172c38;font:17px/1.55 system-ui;margin:4vh auto;width:min(92%,920px)}h1,h2{letter-spacing:-.04em;margin-bottom:.25em}h1{font-size:clamp(36px,6vw,60px);line-height:1.06}h2{margin-top:2em}p{max-width:72ch}table{width:100%;font-variant-numeric:tabular-nums;border-collapse:collapse;background:white;font-size:15px}td,th{text-align:right;padding:.65em;border-bottom:1px solid #dce5e1}th:first-child{text-align:left}tr:first-child{background:#153e42;color:white}label,summary{font-weight:600}select{padding:.5em;font:inherit;margin:.4em 1em .4em .2em}summary{cursor:pointer;color:#00665c;padding:1em 0}details,section,article{overflow:auto}strong{color:#00665c}small{font-size:14px}</style>
    <main><strong>Gaming equity research · Paper simulation</strong><h1>Rank Shift</h1>
    <p>How far did each publisher’s games move from their own recent Steam rankings? Follow one decision, then compare the returns with cash and a long-only gaming basket.</p>
    <h2>December 7, 2026 · Weekly decision</h2>
    <p>PRAGMATA ranked 15th and Resident Evil Requiem ranked 10th on December 6. Their average intensity was (0.86 + 0.91) / 2 = 0.885. Subtracting Capcom’s 28-chart average of 0.060 gives <strong>+0.825</strong>.</p>
    <article><table><tr><th>Issuer</th><th>Latest</th><th>Prior mean</th><th>Score</th><th>Shares</th></tr>""" + ''.join(scores) + """</table></article>
    <p>Top two long, bottom two short. The $500,000 account targeted $125,000 per name using prior prices and 100-share lots. All four simulated orders filled at the December 8 close. The account held them through December 23.</p>
    <details><summary>Why did the earlier basket fail?</summary><p>On November 4, the proposed 11,900-share Sega Sammy short exceeded 1% of 1,032,500 shares traded. The engine rejected all four legs.</p></details>
    <h2>Compare returns</h2>
    <label>Window <select id="scope"><option>November run</option><option>December run</option><option>Invested only</option><option>Including entries</option></select></label>
    <label>Annual borrow <select id="rate"><option>1%</option><option>3%</option><option>5%</option><option>10%</option></select></label>
    """+''.join(parts)+"""
    <p><small>November run starts at the October 23 anchor. December starts at December 2 with fresh capital. The combined views link separate runs and omit the gap. Invested only requires positions at the preceding close and excludes both entry costs. Both comparisons were added after the test. The cash proxy accrues 4-week US Treasury bill rates from the Federal Reserve Board via FRED (DTB4WK). The gaming basket starts each run equally weighted in the four stocks and holds them. Both are gross references. Net includes 17 bp per traded dollar plus assumed borrow. No liquidation or real trades.</small></p>
    <h2>Separate earnings experiment</h2><p>Across seven chronological Nexon quarters, ridge regression reduced mean absolute operating-profit error from ¥8.20bn to ¥6.44bn versus the guidance midpoint. This small historical comparison uses no game inputs and does not drive the portfolio.</p>
    </main><script>
    const scope=document.querySelector('#scope'),rate=document.querySelector('#rate');
    scope.value='November run';rate.value='5%';
    function update(){for(const s of document.querySelectorAll('section'))s.hidden=s.dataset.scope!==scope.value||s.dataset.rate+'%'!==rate.value}
    scope.onchange=rate.onchange=update;update();
    </script></html>"""
    (ROOT/'index.html').write_text(page,encoding='utf8')

if __name__=='__main__':
    build()
