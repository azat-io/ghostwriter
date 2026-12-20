"""Paired sensitivity. Run with python3 -B. No packages or model calls."""
import collections
import random
from statistics import mean
from score import D, load, facts, pairrows, tally

stems=['1','extra','rest','rest2','maint','contrast','final']
def collect(names):
    grades={(i,v):a for s in names for i,v,a in facts(s)}
    wins={(i,frozenset((a,b))):w for s in names for i,a,b,w,_ in pairrows(s)}
    return grades,wins

grades,wins=collect(stems)
late,rated=collect(['late'])
review=grades.copy()
for s in stems:
    keys=load(D/('fact'+s+'.json'))['keys']
    for a in load(D/'review.json'):
        i=a['id']
        if str(i) in keys:
            k=i,keys[str(i)][a['label']]
            review[k]=dict(grades[k],fact=a['fact'],scope=a['scope'],checks=a['checks'])

def ok(g,k):
    return g[k]['fact']==g[k]['scope']==0

def compare(i,v,g,w):
    x=w[i,frozenset(('current',v))]
    vote='W' if x=='current' else 'L' if x==v else x
    a,b=ok(g,(i,'current')),ok(g,(i,v))
    return vote,(vote if a and b else '-'),(vote if a and b else 'W' if a else 'L' if b else 'X')

def counts(ids,v,g=grades,w=wins):
    return [tally(list(col)) for col in zip(*(compare(i,v,g,w) for i in ids))]

dev=range(1,37)
print('DEV. n, admitted, known & total checks, macro, reply words')
for v in ['current','short','none']:
    ck=[grades[i,v]['checks'] for i in dev]
    s=''.join(ck)
    words=[len(a['response'].split()) for a in load(D/'runs.json')
           if a['variant']==v and a['repeat']==1 and a['id'] in dev]
    print(v,len(words),sum(ok(grades,(i,v)) for i in dev),s.count('1'),len(s.strip())-s.count('?'),len(s),
          round(mean(c.count('1')/len(c.replace('?','')) for c in ck),4),round(mean(words),2))
print('W/= /L/X. Raw editor | both admitted | hard veto before editor')
for v in ['none','short']:
    print('vs',v)
    for label,g,w in [('primary',grades,wins),('second fact check',review,wins),('last saved',grades|late,wins|rated)]:
        print(label,*counts(dev,v,g,w))
    changed={i for i,_ in late}
    print('drop affected tasks',*counts(set(dev)-changed,v))
    print('files',*counts(range(201,213),v))
    print('EN contrasts',*counts([*range(101,125),129,130],v))
    print('wins over',v,[i for i in dev if compare(i,v,grades,wins)[2]=='W'])
print('Changed blind comparisons',sum(wins[k]!=w for k,w in rated.items()),'of',len(rated))
# Conservative topical clusters. Not independent sessions or a population sample.
groups=[{4,13,22,28,30},{11,32},{27,36},{25,29},{2,18,21},{1,9,33},{23,26}]
groups+=[{i} for i in dev if i not in set.union(*groups)]
print('Groups',len(groups))
for v in ['none','short']:
    for col in (0,2):
        sums=[(sum({'W':1,'L':-1,'=':0,'X':0}[compare(i,v,grades,wins)[col]] for i in group),len(group)) for group in groups]
        rng=random.Random(41207)
        ratios=[]
        for _ in range(5000):
            sample=rng.choices(sums,k=len(groups))
            ratios.append(sum(x for x,n in sample)/sum(n for x,n in sample))
        ratios.sort()
        print(v,'raw' if not col else 'veto','(W-L)/N',round(sum(x for x,n in sums)/36,3),
              'p2.5, p97.5',round(ratios[124],3),round(ratios[4874],3))
print('Readers, question counts')
for view in ('full','title'):
    totals=collections.Counter()
    for a in load(D/'readers.json').values():
        if a['view']==view: totals.update(a['outcome'])
    print(view,dict(totals))
