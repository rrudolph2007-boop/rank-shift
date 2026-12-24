"""Partial pooling of company-guidance errors. Not a game-revenue model."""
from __future__ import annotations
import csv,datetime as dt,json
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent

def known(day):return (dt.date.fromisoformat(day)+dt.timedelta(days=1)).isoformat()+'T00:00:00+00:00'

def panel():
    releases=json.loads((HERE/'sources/nexon_releases.json').read_text());actual={r['period']:r for r in releases};rows=[]
    for release in releases:
        target=release['next_period'];a=actual.get(target)
        rows.append({'issuer':'3659.T','period':target,'quarter':int(target[-1]),'expectation_type':'company_guidance',
          'guidance_known_at':known(release['published']),'guidance_source':release['url'],'revenue_low_bn':release['next_rev_bn'][0],'revenue_high_bn':release['next_rev_bn'][1],
          'op_low_bn':release['next_op_bn'][0],'op_high_bn':release['next_op_bn'][1],
          'actual_revenue_bn':a['revenue_bn'] if a else None,'actual_op_bn':a['op_bn'] if a else None,
          'actual_known_at':known(a['published']) if a else None,'actual_source':a['url'] if a else None,
          'historical_vintage_verified':False,'quality':'Reported publication dates used as an availability assumption. Original archive vintages and 2023 Q2 v2 revision timing unverified.'})
    return rows

def design(rows,issuers):
    return np.array([[1.]+[float(r['issuer']==s) for s in issuers]+[float(r['quarter']==q) for q in range(1,5)] for r in rows])

def fit(rows,penalty=4):
    issuers=sorted({r['issuer'] for r in rows});x=design(rows,issuers)
    revenue=np.array([(r['revenue_low_bn']+r['revenue_high_bn'])/2 for r in rows])
    midpoint=np.array([(r['op_low_bn']+r['op_high_bn'])/2 for r in rows]);actual=np.array([r['actual_op_bn'] for r in rows]);y=(actual-midpoint)/revenue
    ridge=np.eye(x.shape[1])*penalty;ridge[0,0]=0
    coef=np.linalg.solve(x.T@x+ridge,x.T@y)
    return {'issuers':issuers,'coefficients':coef.tolist(),'penalty':penalty,'n_quarters':len(rows),'distinct_issuers':len(issuers),'historical_guidance_error_envelope_bn':float(np.max(np.abs(actual-midpoint))),
      'uncertainty_status':'Descriptive historical maximum absolute guidance error, not a confidence interval or bound guaranteed for future errors.'}

def predict(model,row):
    correction=float(design([row],model['issuers'])[0]@np.array(model['coefficients']))
    return (row['op_low_bn']+row['op_high_bn'])/2+correction*(row['revenue_low_bn']+row['revenue_high_bn'])/2

def run(out):
    out=Path(out);out.mkdir(parents=True,exist_ok=True);rows=panel();config=json.loads((HERE/'protocol.json').read_text())['quarterly_guidance_model'];trials=[]
    for r in rows:
        train=[a for a in rows if a['actual_known_at'] is not None and a['actual_known_at']<=r['guidance_known_at'] and a['period']<r['period']]
        if len(train)<config['minimum_mature_quarters']:continue
        model=fit(train,config['ridge_group_penalty']);point=predict(model,r);record={**r,'training_quarters':len(train),'last_training_actual_known_at':max(a['actual_known_at'] for a in train),'guidance_mid_op_bn':(r['op_low_bn']+r['op_high_bn'])/2,'predicted_op_bn':point,'descriptive_noise_envelope_bn':model['historical_guidance_error_envelope_bn'],'model':model,'investment_grade':False}
        trials.append(record)
    measured=[r for r in trials if r['actual_op_bn'] is not None]
    result={'model':'partial-pooled company-guidance bias, no game inputs','panel_rows':len(rows),'mature_quarters':sum(r['actual_op_bn'] is not None for r in rows),'evaluated_quarters':len(measured),'distinct_issuers':1,
      'guidance_midpoint_mae_bn':float(np.mean([abs(r['actual_op_bn']-r['guidance_mid_op_bn']) for r in measured])) if measured else None,
      'partial_pool_mae_bn':float(np.mean([abs(r['actual_op_bn']-r['predicted_op_bn']) for r in measured])) if measured else None,
      'prediction_records':trials,'warning':'Small one-issuer exploratory sample. No analyst-consensus baseline, game-sales fit, calibrated intervals or independent unseen evaluation.'}
    (out/'guidance_model_results.json').write_text(json.dumps(result,indent=2),encoding='utf8')
    with (out/'issuer_quarter_panel.csv').open('w',newline='',encoding='utf8') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    print(json.dumps({k:v for k,v in result.items() if k!='prediction_records'},indent=2));return result

if __name__=='__main__':run(HERE/'results')
