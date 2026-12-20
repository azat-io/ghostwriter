"""Compare the supplementary runs ONLY on families with a variable required flag."""
import csv,sys,collections
from pathlib import Path as P
from score import D,load,tally,facts,pairrows

base=list(csv.DictReader(open(D.parent/'repeats.csv')))
variants=['current','none','short']
def changed(i):
    return any(len({r[c] for r in base if r['repeat']!='all' and int(r['task'] if r['task']!='all' else 0)==i and r['variant']==v})>1
               for c in ['factFail','scopeFail'] for v in variants)
ids=[i for i in range(1,37) if changed(i)]
print('IDs with at least one variable required flag',ids)
runs=load(D/'runs.json')
records=[]
for rep in [4,5]:
    inputs={(t['id'],t['variant']):t for t in runs if t['repeat']==rep}
    terms=[f'rep{rep}{suffix}' for suffix in 'ab']
    marks={(i,v):a for s in terms for i,v,a in facts(s)}
    assert set(marks)==set(inputs)=={(i,v) for i in ids for v in variants}
    votes={}
    for s in terms:
        for i,x,y,w,_ in pairrows(s):
            for u,v in [(x,y),(y,x)]: votes[i,u,v]='W' if w==u else 'L' if w==v else w
    for v in variants:
        xs=[marks[i,v] for i in ids]
        checks=''.join(x['checks'] for x in xs)
        pairs=[tally([votes[i,v,b] for i in ids]) if b!=v else '-' for b in variants]
        print(rep,v,len(xs),'eligible',sum(x['fact']==x['scope']==0 for x in xs),
              'fact, scope',sum(x['fact']==1 for x in xs),sum(x['scope']==1 for x in xs),
              'unknown flags',sum(x[c] is None for c in ['fact','scope'] for x in xs),
              'checks',checks.count('1'),len(checks)-checks.count('?'),'unassessed',checks.count('?'),'vs current, none, short',*pairs)
        for i,x in zip(ids,xs):
            records.append([rep,i,v,x['fact'],x['scope'],x['checks'],*x['scores'],*[votes.get((i,v,b),'-') for b in variants]])
with (P(sys.argv[1])/'unstable.csv').open('w') as file:
    w=csv.writer(file,lineterminator='\n');w.writerow(['repeat','task','variant','factFail','scopeFail','checks','clarity','order','economy','voice','vs_current','vs_none','vs_short'])
    w.writerows(records)
for v in variants:
    flags={i:''.join('1' if f==s==0 else '0' for r,j,u,f,s,*_ in records if (i,v)==(j,u)) for i in ids}
    print(v,'eligible in repeats 4 and 5',dict(collections.Counter(flags.values())))
