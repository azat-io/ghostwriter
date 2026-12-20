#!/usr/bin/env python3
"""Rebuild the summary from saved diagnostics, without either linter or a network."""
from collections import Counter
import csv
import hashlib
import json
from pathlib import Path
import sys
p = Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parent
def get(stem):
    with (p/(stem+'.csv')).open(encoding='utf-8') as f:
        return list(csv.DictReader(f))

counts = get('counts')
alerts = get('alerts')
deltas = get('delta')
docs = {r['id']:r for r in counts}
tools = ['Vale/write-good','textlint/write-good','Vale/Microsoft']
keys = list(csv.DictReader(Path(__file__).with_name('contrast.csv').read_text().splitlines()))
assert len(docs) == len(counts) == 91 and len(keys)==20 and len(deltas)==60
assert all(r['id'] in docs and r['tool'] in tools for r in alerts)
bytool = Counter((r['id'],r['tool']) for r in alerts)
for doc in docs:
    for t in tools:
        assert int(docs[doc][t])==bytool[doc,t]
dev = {n for n in docs if n[0].isdigit()}
assert len(dev)==10
sites = [Counter((r['id'],int(r['line']),int(r['column'])) for r in alerts if r['id'] in dev and r['tool']==t) for t in tools]
assert sites[0]==sites[1]
def summary(kinds):
    result = Counter()
    for key in keys:
        family=key['family']
        tally = []
        for v in ('source','broken','paraphrase'):
            n='probe-'+family+'-'+v
            assert hashlib.sha256((key[v]+'\n').encode()).hexdigest()==docs[n]['sha256']
            tally.append(sum(bytool[n,t] for t in kinds))
        for t in kinds:
            delta,=[row for row in deltas if row['family']==family and row['tool']==t]
            values=[bytool['probe-'+family+'-'+v,t] for v in ('source','broken','paraphrase')]
            assert values==[int(delta[v]) for v in ('source','broken','paraphrase')]
            assert values[1]-values[0]==int(delta['broken_minus_source'])
            assert values[2]-values[0]==int(delta['paraphrase_minus_source'])
        for i,variant in enumerate(('broken','paraphrase'),1):
            relation='fewer' if tally[i]<tally[0] else 'more' if tally[i]>tally[0] else 'same'
            result[variant+'_'+relation]+=1
    return {k:result[k] for k in ('broken_fewer','broken_same','broken_more','paraphrase_fewer','paraphrase_same','paraphrase_more')}
data={
    'dev':{t:{'alerts':sum(sites[i].values()),'nonempty':sum(bytool[n,t]>0 for n in dev)} for i,t in enumerate(tools)},
    'contrast':{'+'.join(k):summary(k) for k in [[t] for t in tools]+[[tools[0],tools[2]]]},
}
print(json.dumps(data,indent=2))
