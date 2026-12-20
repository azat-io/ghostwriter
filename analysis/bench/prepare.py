"""In a disposable experiment worktree, create extra fixtures in a pristine checkout."""
import json,shutil,sys,subprocess
from pathlib import Path as P
b=P(__file__).resolve().parent
f=P('test/fixtures'); t=f/'regression-tasks.json'
assert subprocess.check_output(['git','branch','--show-current']).decode().strip().startswith('experiment/')
assert subprocess.check_output(['git','rev-parse','HEAD']).decode().strip()=='bacf48d03172cccbb02e3705b5eea85137d987a6'
doc=json.loads(subprocess.check_output(['git','show','HEAD:'+str(t)]))
if t.read_bytes()!=subprocess.check_output(['git','show','HEAD:'+str(t)]) or (f/'inputs').exists(): raise SystemExit('Use a new worktree.')
for file in ['cases/tasks.json','maintainers/tasks.json','cases/generated.json']:
 doc['evals']+=json.loads((b/file).read_text())
if '--final' in sys.argv:
 for x in json.loads((b/'reserve/reserve.json').read_text()):
  x['split']='holdout';doc['evals'].append(x)
shutil.copytree(b/'maintainers/inputs',f/'inputs')
t.write_text(json.dumps(doc,ensure_ascii=False,indent=2)+'\n')
