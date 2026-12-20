"""Rebuild the separate 3-run dev panel, never reusing partial answers."""
import csv,sys,hashlib,collections
from pathlib import Path as P
from statistics import mean
from score import D,load,tally,pairrows,facts,scores

variants=['current','none','short']
tags={1:['1','extra','rest','rest2'],2:['rep2'+k for k in 'abc'],3:['rep3'+k for k in 'abc']}
runs=load(D/'runs.json')
for a in runs:assert hashlib.sha256(a['response'].encode()).hexdigest()==a['sha256']
answers={(a['repeat'],a['id'],a['variant']):a['response'] for a in runs}
verdicts={}
decisions={}
for r,streams in tags.items():
    for stem in streams:
        for i,v,t in facts(stem):
            assert (r,i,v) not in verdicts
            verdicts[r,i,v]=t
        for i,v,w,win,_ in pairrows(stem):
            for x,y in [(v,w),(w,v)]:decisions[r,i,x,y]='W' if win==x else 'L' if win==y else win
assert len(verdicts)==324 and len(decisions)==648
def admit(k):
    x=verdicts[k]
    return x['fact']==x['scope']==0
def vote(k,b):
    raw=decisions[(*k,b)]
    a,c=admit(k),admit((*k[:2],b))
    return raw,(raw if a and c else 'W' if a else 'L' if c else 'X')
def summary(v,keys):
    xs=[verdicts[k] for k in keys]
    ck=''.join(t['checks'] for t in xs)
    def error(f):
        vals=[x[f] for x in xs]
        return f"{vals.count(1)}/{len(vals)-vals.count(None)}"
    def votes(b):
        return [tally(list(v)) for v in zip(*(vote(k,b) for k in keys))] if b!=v else ['-','-']
    return [len(keys),error('fact'),error('scope'),sum(map(admit,keys)),f"{ck.count('1')}/{len(ck)-ck.count('?')}",ck.count('?'),round(mean(x['checks'].count('1')/len(x['checks'].replace('?','')) for x in xs if x['checks'].strip('?')),3),scores(xs),scores([verdicts[k] for k in keys if admit(k)]),round(mean(len(answers[k].split()) for k in keys),1),*[s for b in variants for s in votes(b)]]
out=P(sys.argv[1]);out.mkdir(exist_ok=True)
with (out/'repeats.csv').open('w') as f:
    writer=csv.writer(f,lineterminator='\n')
    writer.writerow(['repeat','task','variant','n','factFail','scopeFail','eligible','checks','unknown','macro','C/O/E/V','eligibleScores','words',*[p+b for b in variants for p in ['raw_','veto_']]])
    for r in (1,2,3,'all'):
        for i in ['all',*range(1,37)]:
            for v in variants:
                keys=sorted(k for k in verdicts if k[2]==v and (r=='all' or k[0]==r) and (i=='all' or k[1]==i))
                row=[r,i,v,*summary(v,keys)]
                writer.writerow(row)
                if i=='all':print(*row)
for b in ['none','short']:
    for j in (0,1):
        paths=collections.defaultdict(list)
        for i in range(1,37):paths[''.join(vote((r,i,'current'),b)[j] for r in (1,2,3))].append(i)
        print(b,['editor','veto'][j],dict(sorted(paths.items())))
