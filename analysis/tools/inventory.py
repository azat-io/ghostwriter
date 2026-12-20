"""Check case coverage, surviving hashes and anonymous readouts, print cost proxies."""
from pathlib import Path
import json,hashlib,collections
b=Path(__file__).resolve().parents[1]/'bench'
d=b/'data'
def read(p):return json.loads(p.read_text())
runs=read(d/'runs.json')
packets=read(d/'packets.json')
lookup={(r['id'],r['variant'],r['repeat']):r for r in runs}
assert len(lookup)==len(runs)
index={p['packet']:p for p in packets}
assert len(index)==len(packets)
assert sum(len(t['cases']) for t in packets)==len(runs)
for entry in runs:
    p=index[entry['packet']]
    assert p['variant']==entry['variant'] and p['repeat']==entry['repeat']
    assert entry['id'] in p['cases']
    assert hashlib.sha256(entry['response'].encode()).hexdigest()==entry['sha256']
for task in range(1,37):
    for v in ['current','short','none']:
        for n in [1,2,3]:assert (task,v,n) in lookup
print('Writer sessions, replies, whitespace-delimited words',len(index),len(runs),sum(len(r['response'].split()) for r in runs))
print('Replies',collections.Counter(r['variant'] for r in runs))
for role in ('jury','fact'):
    decisions=0; files=sorted(d.glob(role+'*.json'))
    for f in files:
        x=read(f);answers=x['verdicts']
        assert len(x['keys'])==len(answers)
        assert set(x['keys'])=={str(row['id']) for row in answers}
        for row in answers:
            assert len(row)==4 and len(x['keys'][str(row['id'])])==3
            decisions+=len(row)-1
    print(role,'sessions and decisions',len(files),decisions)
panels=read(d/'publication.json')
for n,panel in panels.items():
    wins=collections.Counter(panel['keys'][str(i)].get(w,w) for i,w,_ in panel['verdicts'])
    print('publication',n,'notes',panel['withNotes'],dict(wins))
for r in read(d/'readers.json').values():
    assert len(r['key'])==len(r['answers'])==len(r['outcome'])
    if r['variant']!='input':assert r['text'] in lookup[r['task'],r['variant'],1]['response']
for r in read(d/'clients.json').values():assert r['text'] in lookup[23,r['variant'],1]['response']
for v in ('current','short'):assert read(d/'count.json')[v][0] in lookup[13,v,1]['response']
print('Readings',len(read(d/'readers.json')),len(read(d/'clients.json')),2)
print('Dialogue outputs',sum(len(x) for x in read(d/'dialogues.json').values()))
