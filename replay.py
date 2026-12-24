"""Offline replay of the saved decisions. No downloads, orders or ledger writes."""
from pathlib import Path
from datetime import date, datetime
import csv, json, math, statistics

HERE = Path(__file__).resolve().parent

def check(condition, label):
    if not condition:
        raise ValueError(label)

def close(a, b):
    return math.isclose(a, b, rel_tol=1e-10, abs_tol=1e-9)

def size(run, decision, prior, nav, case, show):
    cfg = run['config']
    symbols = cfg['symbols']
    chart = decision['chart']
    days = sorted(chart)
    check(len(days)==29 and days[-1]<=decision['date'], 'chart window')
    cutoff = datetime.fromisoformat(decision['cutoff'])
    check(datetime.fromisoformat(prior['received']) < cutoff and prior['source']==decision['reference_date'], 'market cutoff')
    check(datetime.fromisoformat(decision['provenance']['captured_at']) < cutoff, 'rank cutoff')
    elapsed = (datetime.fromisoformat(decision['recorded'])-datetime.fromisoformat(decision['cutoff'])).total_seconds()
    check(0<=elapsed<300, 'decision timing')
    scores = {}
    for s in symbols:
        values = [chart[d][s] for d in days]
        mean = sum(values[:-1])/28
        scores[s] = values[-1]-mean
        check(close(scores[s],decision['scores'][s]),'score')
        if show:
            print(f"{s}  latest {values[-1]:.4f}  prior mean {mean:.4f}  score {scores[s]:+.6f}")
    order = sorted(symbols,key=scores.get)
    weights = {s:-.25 if s in order[:2] else .25 for s in symbols}
    check(weights==decision['weights'],'weights')
    lot = cfg['lot_size']
    targets = {s:math.trunc(nav*weights[s]/(prior['usd'][s])/lot)*lot for s in symbols}
    check(targets=={o['symbol']:o['target_shares'] for o in case['orders'][decision['date']]},'sizing')
    if show:
        print('Issuer intensities',days[-1],chart[days[-1]])
        print('Targets',targets)
    return targets

def replay(run, rate):
    cfg = run['config']
    case = run['cases'][str(rate)]
    marks = run['marks']
    positions = dict.fromkeys(cfg['symbols'],0)
    nav = cash = cfg['initial_virtual_cash_usd']
    check(nav==case['nav'][0], 'anchor')
    rates = json.loads((HERE/'treasury.json').read_text(encoding='utf8'))['rates']
    initial = marks[0]['usd']
    def basket(mark):
        return sum(mark['usd'][s]/initial[s] for s in positions)/len(positions)
    baskets = {d['execution_date']:d for d in run['decisions'] if d.get('chart')}
    rows = []
    for i,(a,b) in enumerate(zip(marks,marks[1:]),1):
        day = b['date']
        days = (date.fromisoformat(day)-date.fromisoformat(a['date'])).days
        old = {s:a['usd'][s] for s in positions}
        new = {s:b['usd'][s] for s in positions}
        invested = any(positions.values())
        long = sum(q*(new[s]-old[s]) for s,q in positions.items() if q>0)
        short = sum(q*(new[s]-old[s]) for s,q in positions.items() if q<0)
        borrow = sum(-q*old[s] for s,q in positions.items() if q<0)*rate/100*days/365
        cash -= borrow
        fees = fills = 0
        rejected = []
        if day in baskets:
            d = baskets[day]
            show = rate==5 and day=='2026-12-08'
            ref = next(j for j,m in enumerate(marks[:i]) if m['source']==d['reference_date'])
            targets = size(run,d,marks[ref],case['nav'][ref],case,show)
            delta = {s:targets[s]-positions[s] for s in positions}
            for s,q in delta.items():
                if abs(q)>b['limit'][s]:
                    rejected.append('Volume cap '+s)
                    break
            if not rejected:
                fees = sum(abs(q)*new[s] for s,q in delta.items())*(cfg['stock_cost_bps_each_way']+cfg['fx_cost_bps_each_way'])/10000
                after = nav+long+short-borrow-fees
                weights = [targets[s]*new[s]/after for s in positions]
                check(sum(map(abs,weights))<=1.05 and abs(sum(weights))<=.05 and max(map(abs,weights))<=.30,'exposure')
                cash -= sum(q*new[s] for s,q in delta.items())+fees
                positions = targets
                fills = sum(q!=0 for q in delta.values())
            if show:
                print('Simulated close',day,'fees USD',round(fees,2))
        check(rejected==b['rejected'] and positions==case['positions'][i],day+' holdings')
        if rate==5:
            check(fills==b['fills'] and positions==b['positions'],'fill count')
        next_nav = cash+sum(q*new[s] for s,q in positions.items())
        check(close(next_nav,case['nav'][i]),day+' NAV')
        # Use a US observation strictly before the start of the holding interval.
        rate_date = max(d for d in rates if d < a['date'])
        discount = rates[rate_date]/100
        # Accrue the discount on a 28-day bill at its implied purchase price.
        cash_proxy = days*discount/(360-28*discount)
        gaming = basket(b)/basket(a)-1
        rows.append(dict(date=day,rate=rate,invested=invested,nav=next_nav,net=next_nav/nav-1,
                         gross=(long+short)/nav,treasury=cash_proxy,rate_date=rate_date,
                         gaming=gaming,long_usd=long,
                         short_usd=short,fees=fees,borrow=borrow,fills=fills,rejection=' '.join(rejected)))
        nav = next_nav
    return rows

def summary(label, rows):
    def compound(k):
        return math.prod(1+r[k] for r in rows)-1
    wealth = peak = 1
    dd = 0
    for r in rows:
        wealth *= 1+r['net']
        peak = max(wealth,peak)
        dd = min(dd,wealth/peak-1)
    gross,net,tbill,gaming = map(compound,('gross','net','treasury','gaming'))
    print(label,len(rows),*(f'{x:+.4%}' for x in (gross,net,tbill,net-tbill,gaming,net-gaming,dd)))
    return net

def main():
    runs = json.loads((HERE/'sample.json').read_text(encoding='utf8'))
    all_rows = []
    print('Scope N Gross Net Treasury Net-Treasury Gaming Net-Gaming Drawdown')
    for rate in (1,3,5,10):
        first,second = [replay(run,rate) for run in runs]
        rows = first+second
        all_rows.extend(rows)
        active = [r for r in rows if r['invested']]
        check(len(active)==20,'invested count')
        if rate==5:
            for label,part in [('October-November',first),('December',second)]:
                summary(label,part)
                print('USD long short fees borrow fills',*[round(sum(r[k] for r in part),2) for k in ('long_usd','short_usd','fees','borrow','fills')])
            summary('Including entries',[r for r in rows if r['invested'] or r['fills']])
            returns = [r['net'] for r in active]
            print('Conditional Sharpe',statistics.mean(returns)/statistics.stdev(returns)*math.sqrt(252))
            print('Worst',min(active,key=lambda r:r['net'])['date'],min(returns))
        summary(f'Invested {rate}%',active)
    with (HERE/'daily.csv').open('w',newline='',encoding='utf8') as out:
        writer = csv.DictWriter(out,fieldnames=all_rows[0])
        writer.writeheader()
        writer.writerows(all_rows)

if __name__=='__main__':
    main()
