"""Rebuild tables using sanitized judgements. Stdlib only. No model calls."""
import collections,statistics,json,sys,hashlib,random,itertools,csv
from pathlib import Path as P
D=P(__file__).resolve().parent/'data'
def load(path):return json.loads(path.read_text())
def save(path,x):path.write_text(json.dumps(x,indent=2,ensure_ascii=False)+'\n')
def pairrows(stem):
 j=load(D/('jury'+stem+'.json'))
 for t in j['verdicts']:
  i=str(t['id']);k=j['keys'][i]
  for ab,(who,reason) in ((p,q) for p,q in t.items() if p!='id'):
   assert who in [*ab,'=','X']
   yield int(i),k[ab[0]],k[ab[1]],k.get(who,who),reason
def facts(stem):
 f=load(D/('fact'+stem+'.json'))
 for t in f['verdicts']:
  i=str(t['id'])
  for c,v in f['keys'][i].items():
   a=t[c]
   assert set(a['checks'])<=set('10?') and all(s in (0,1,2) for s in a['scores']) and len(a['scores'])==4
   yield int(i),v,a
def ratio(xs):return f'{sum(x==1 for x in xs)}/{sum(x!=None for x in xs)}'
def mean(xs):return round(statistics.mean(xs),3) if xs else None
def scores(xs):return '/'.join(str(mean(list(d))) for d in zip(*[x['scores'] for x in xs])) or '—'
def tally(xs):return '/'.join(str(xs.count(t)) for t in ['W','=','L','X'])
def language(i):
 if i==128:return 'mix'
 if 125<=i<=127:return 'ru'
 return 'en'
def split(i):
 return 'holdout' if 37<=i<=40 else 'reserve' if i>=901 else 'files' if 201<=i<=212 else 'dev-late' if i<=36 and i not in (1,4,6,7,12,15,18,33,34,35) else 'dev' if i<=36 else 'contrast'
def main(out):
 out.mkdir(exist_ok=True)
 runs={(r['id'],r['variant']):r for r in load(D/'runs.json') if r['repeat']==1}
 for r in runs.values():assert hashlib.sha256(r['response'].encode()).hexdigest()==r['sha256']
 details={};pairs={};readers=collections.defaultdict(list)
 for r in load(D/'readers.json').values():
  if r['view']=='full':readers[r['task'],r['variant']]+=r['outcome']
 meta={t['id']:t for t in load(D.parent/'cases/dev.json')}
 for sub in ('maintainers','cases','reserve'):
  p=D.parent/sub/('reserve.json' if sub=='reserve' else 'tasks.json')
  if p.exists():
   k=load(p.with_name('key.json'))
   for t in load(p):meta[t['id']]={'name':t['name'],'genre':k[t['name']]['genre'],'family':k[t['name']]['family']}
 if (D/'holdout-meta.json').exists():
  for t in load(D/'holdout-meta.json'):meta[t['id']]=t
 parts=['1','maint','contrast','extra','final','rest','rest2']
 for stem in parts:
  if not (D/('fact'+stem+'.json')).exists():continue
  for i,v,a in facts(stem):
   assert (i,v) not in details
   details[i,v]=a
  for i,u,v,w,why in pairrows(stem):
   for left,right in [(u,v),(v,u)]:
    pairs[i,left,right]='W' if w==left else 'L' if w==right else w
 variants=['current','none','short','lookup','front','back']
 def calc(keys):
  xs=[details[k] for k in keys]
  good=[a for a in xs if a['fact']==a['scope']==0]
  ck=''.join(x['checks'] for x in xs);n=len(xs)
  dec=sum([readers[k] for k in keys],[])
  return [n,ratio([x['fact'] for x in xs]),ratio([x['scope'] for x in xs]),f'{len(good)}/{n}',f'{ck.count("1")}/{len(ck)-ck.count("?")}',ck.count('?'),mean([x['checks'].count('1')/(len(x['checks'])-x['checks'].count('?')) for x in xs if x['checks'].strip('?')]),scores(xs),scores(good),f"{dec.count('wrong')}/{len(dec)}",dec.count('unknown'),*[tally([pairs[i,v,b] for i,v in keys if (i,v,b) in pairs]) for b in variants],mean([len(runs[k]['response'].split()) for k in keys]),len(ck)]
 header=['n','factFails','scopeFails','eligible','checks','unknown','macro','C/O/E/V','eligibleScores','readerWrong','readerUnknown',*['vs_'+x for x in variants],'replyWords','plannedChecks']
 rows=[]
 for i,v in sorted(details):
  t=meta[i];rows.append([i,t['name'],t['genre'],language(i),split(i),v,*calc([(i,v)])])
 with (out/'tasks.csv').open('w') as f:
  w=csv.writer(f,lineterminator='\n');w.writerow(['id','task','genre','language','set','variant']+header);w.writerows(rows)
 for mode in ['set','genre']:
  vals=collections.defaultdict(list)
  for i,v in sorted(details):vals[language(i),split(i) if mode=='set' else meta[i]['genre'],v].append((i,v))
  with (out/(mode+'.csv')).open('w') as f:
   w=csv.writer(f,lineterminator='\n');w.writerow(['lang',mode,'variant']+header)
   for k,keys in sorted(vals.items()):w.writerow([*k,*calc(keys)])
 inv={(i,frozenset([a,b])):w for i,a,b,w,_ in pairrows('2')}
 same=[inv[i,frozenset([a,b])]==w for i,a,b,w,_ in pairrows('1')]
 print('side check',sum(same),len(same))
 print('raw',len(rows),'answers',len(details))
 lines=['# Результаты по сериям','','Обязательные ошибки даны отдельно от предпочтений. Ясность, порядок, экономность, голос по шкале 0–2 для прошедших обе проверки. W/= /L/X — победы, ничьи, поражения и два непригодных. Для current приведён счёт с каждым простым контролем. Для остальных — с current. Ключ и макро учитывают только известные оценки. В № 19 у none и short по одному пропуску, полные знаменатели в plannedChecks. В readerWrong знаменатель включает неизвестные ответы, они вынесены в readerUnknown. Все ответы и причины в [данных](data/).','','|Язык и набор|Условие|Факт|Границы|Годны|Ключ|Макро|Я/П/Э/Г годных|Соперник и счёт|Слов в ответе|','|---|---|---|---|---|---|---|---|---|---|']
 for r in csv.DictReader(open(out/'set.csv')):
  rec=['%s %s'%(r['lang'],r['set']),r['variant'],*[r[k] for k in header[1:5]],r['macro'],r['eligibleScores'],', '.join(v+' '+r['vs_'+v] for v in variants if r['vs_'+v]!='0/0/0/0' and ('current' in (v,r['variant']))),r['replyWords']]
  lines.append('|'+'|'.join(rec)+'|')
 (out/'results.md').write_text('\n'.join(lines)+'\n')
if __name__=='__main__':main(P(sys.argv[1]))
