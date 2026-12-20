"""Prepare counterbalanced panels for judging publication text in existing replies."""
import json,random,sys
from pathlib import Path as P
B=P(__file__).resolve().parent
def load(f):return json.loads(f.read_text())
def save(f,d):f.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
requests={int(t['id']):t['prompt'] for t in load(P('test/fixtures/regression-tasks.json'))['evals']}
responses={(r['id'],r['variant']):r['response'].strip() for r in load(B/'data/runs.json') if r['repeat']==1}
hr='\n---\n'
chosen=[i for i in range(1,37) if responses[i,'current'].count(hr)==1 and responses[i,'short'].count(hr)<=1][:12]
out=P(sys.argv[1]);out.mkdir()
labels={}
for index,(notes,swap) in enumerate([(True,False),(False,True),(False,False),(True,True)],1):
    rng=random.Random(41207)
    panel=[];name='side'+str(index);labels[name]={}
    for i in chosen:
        vs=['current','short'];rng.shuffle(vs)
        if swap:vs.reverse()
        k=dict(zip('AB',vs));labels[name][i]=k
        answers={l:responses[i,v] if notes else responses[i,v].split(hr)[0].strip() for l,v in k.items()}
        panel.append(dict(id=i,request=requests[i],**answers))
    save(out/(name+'.json'),panel)
save(out/'key.json',labels)
print(chosen)
