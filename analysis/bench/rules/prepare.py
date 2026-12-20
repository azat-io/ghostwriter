"""Append the optional English probes to an unmodified disposable test fixture."""
import subprocess as sp, json
from pathlib import Path
def git(*args):
    return sp.check_output(['git',*args])
fixture=Path('test/fixtures/regression-tasks.json')
if (not git('branch','--show-current').startswith(b'experiment/')
    or git('rev-parse','HEAD').strip()!=b'bacf48d03172cccbb02e3705b5eea85137d987a6'
    or git('show','HEAD:'+str(fixture))!=fixture.read_bytes()):
    raise SystemExit('Use a fresh experiment/* worktree at BASE.')
data=json.loads(fixture.read_text())
data['evals'].extend(json.loads(Path(__file__).with_name('probes.json').read_text())['evals'])
fixture.write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n')
