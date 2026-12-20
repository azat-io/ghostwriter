"""Recreate writer or blind judge inputs outside a clean BASE checkout; makes no model calls."""
import json,hashlib,subprocess,sys,shutil,random
from pathlib import Path as P
B=P(__file__).resolve().parent
def read(f):return json.loads(f.read_text())
def save(f,a):f.write_text(json.dumps(a,ensure_ascii=False,indent=2)+'\n')
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def skillhash(f):
 h=hashlib.sha256()
 for p in sorted(f.rglob('*')):
  if p.is_file():h.update(p.relative_to(f).as_posix().encode()+b'\0'+p.read_bytes()+b'\0')
 return h.hexdigest()
mode,name,target=sys.argv[1:4]
target=P(target).resolve()
assert not target.exists()
assert all(sha(P(f))==v for f,v in read(B/'base-hashes.json').items()),'Use pristine BASE'
D=B/'data'
packets=read(D/'packets.json')
t=read(P('test/fixtures/regression-tasks.json'))['evals']+read(B/'cases/tasks.json')+read(B/'cases/generated.json')+read(B/'maintainers/tasks.json')+read(B/'reserve/reserve.json')
def idx(i):return next(a for a in t if int(a['id'])==int(i))
if mode=='writer':
 p=next(x for x in packets if x['packet']==name)
 variant=p['variant']
 # Never put prompts or answers to any other condition in the writer directory.
 import tempfile
 with tempfile.TemporaryDirectory(dir=target.parent) as td:
  temp=P(td);v=temp/'variants';inv=temp/'verify';prec=temp/'precision'
  for script,folder in [('build.py',v),('invoice.py',inv),('precision.py',prec)]:subprocess.run([sys.executable,'-B',B.parent/'experiments'/script,folder],check=True)
  t+=read(v/'long.json')+read(inv/'charges.json')+read(prec/'tasks.json')
  for src in [B/'maintainers/inputs',v/'inputs']:shutil.copytree(src,temp/'inputs',dirs_exist_ok=True)
  save(temp/'cases.json',[idx(i) for i in p['cases']])
  sk={'current':P('skills/ghostwriter'),'short':B/'short','none':'-','marked':prec/'marked'}.get(variant,v/variant)
  if variant in ('humanizer','strunk'):sk=P(sys.argv[4])
  if sk!='-':assert skillhash(sk)==p['skill']
  assert sha(B/'packet.mjs')==p['runner'] and sha(P('test/rubric.md'))==p['rubric']
  subprocess.run(['node',B/'packet.mjs',P.cwd(),target,sk,temp/'cases.json',','.join(map(str,p['cases']))],check=True)
  assert sha(target/'requests.md')==p['prompt']
  assert {f.name:sha(f) for f in (target/'inputs').glob('*')}==p['files']
 print('Writer packet verified',name)
elif mode in ('fact','jury'):
 result=read(D/(mode+name+'.json'));key=result['keys']
 answers={(r['id'],r['variant']):r['response'].strip() for r in read(D/'runs.json') if r['repeat']==(int(name[3]) if name.startswith('rep') else 1)}
 if name=='late':
  for a in read(D/'superseded.json'):
   r=a['later'];answers[r['id'],r['variant']]=r['response'].strip()
 target.mkdir()
 rows=[]
 for i,labels in key.items():
  item=idx(i)
  x=dict(id=i,request=item['prompt'],inputs={f:(B/'maintainers'/f).read_text() for f in item['files']},answers={c:answers[int(i),v] for c,v in labels.items()})
  if mode=='fact':x.update(checks=item['expectations'])
  rows.append(x)
 save(target/'items.json',rows)
 shutil.copy('test/rubric.md',target/'rubric.md')
elif mode=='reader':
 r=read(D/'readers.json')[name]
 target.mkdir()
 save(target/'card.json',{k:r[k] for k in ('role','text','questions')})
else:raise ValueError(mode)
