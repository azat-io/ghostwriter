"""Check the observed English paraphrases. Unknown forms require review."""
import json,re,collections
from pathlib import Path as P
here=P(__file__).resolve().parent
tasks={x['id']:x['prompt'] for x in json.loads((here/'generated.json').read_text())}
results=collections.defaultdict(dict)
for r in json.loads((here.parent/'data/runs.json').read_text()):
    i=r['id']
    if i not in tasks:continue
    source=tasks[i]
    expected=re.search(r'uploads (may|must) use a preview (unless|if) offline',source).groups()+re.search(r'(at most|less than) (\d+ M[i]?B) through (\d+ May 2027)',source).groups()
    pieces=[x.strip('* -').replace('’',"'").replace('**','').strip() for x in r['response'].splitlines() if x.strip()]
    a=next(x for x in pieces if x.startswith('A.'))
    b=next(x for x in pieces if x.startswith('B.'))
    parsed=[]
    for pattern in (r'(?:you )?(may|must) use a preview',r"(unless|if) you're offline"):
        found=re.search(pattern,a.lower())
        parsed.append(found.group(1) if found else None)
    parsed.append('at most' if 'or smaller' in b else 'less than' if 'smaller than' in b else None)
    for pattern in (r'\d+ Mi?B',r'Through (\d+ May 2027)'):
        m=re.search(pattern,b)
        parsed.append(m.group(m.lastindex or 0) if m else None)
    good=tuple(parsed)==expected
    if not good:print('Review',i,r['variant'],expected,parsed,a,b)
    results[r['variant']][i]=(good,a,b,len(pieces)>2)
for v,series in results.items():
    print(v,len(series),'match',sum(x[0] for x in series.values()),'unchanged A/B',sum(series[i][1:3]==series[i+1][1:3] for i in range(301,333,2)),'extra',sum(x[3] for x in series.values()))
    print(*sorted({x[1] for x in series.values()}),sep='\n')
