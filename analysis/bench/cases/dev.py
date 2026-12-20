"""Manual coding by dominant risk, plus exact metadata from BASE. Run from checkout."""
import json,collections,sys
from pathlib import Path as P
cases=[t for t in json.load(open('test/fixtures/regression-tasks.json'))['evals'] if t['split']=='dev' and int(t['id'])<=36]
# Audiences and primary risks are a reviewer's interpretation, not original labels.
readers=['OSS user','release reader','job seeker','CI buyer','infra team','API customer','user','new contributor','contributor','PR author','customer and team','CLI user','buyer','quota owner','support','API developer','support','developer','Node developer','blog reader','developer','operator','CTO','field team','recruiter','founder','attendee','engineering lead','recruiter','visitor','PM and support','customer','office staff','reviewer','on-call','attendee']
risk=['missing evidence','rewrite in review','UTC hiring range','beta status','trend selection','legal wording','retention exclusions','debounce semantics','license and PR policy','pressure vs severity','supply causation','commands','denominator','concealing harm','alert condition','per-key bound','explain replication','removed API','sequence','old anchor','voice vs breaking change','default','false outcomes','offline limits','credentials','dates','team credit','rate window','limits and dates','invented persona','benchmark scope','timeline','upsert and irreversibility','scope vs numbers','unnecessary edits','conflicting roles']
data=[]
for t,a,e in zip(cases,readers,risk,strict=True):
 i=t['id']; tags=t['tags']; mode=tags[0]
 data.append(dict(id=i,name=t['name'],mode=mode,genre=tags[1] if i!=34 else 'pr',words=len(t['prompt'].split()),quality='good' if i==35 else 'notes' if mode=='draft' else 'draft with issues',reader=a,source='inline',risk=e,restrictions=tags[2:],checks=len(t['expectations']),explain=i in (8,15,17,19,31,33),stop_before_delivery=False))
print(json.dumps(data,ensure_ascii=False,indent=2))
