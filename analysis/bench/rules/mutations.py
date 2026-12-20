"""Use ONLY in a disposable experiment/* worktree at BASE after pnpm install."""
import subprocess as sp
from pathlib import Path
import sys, os, json

base='bacf48d03172cccbb02e3705b5eea85137d987a6'
def git(*args):
    return sp.check_output(['git', *args], text=True).strip()
if not (git('rev-parse','HEAD') == base and git('branch','--show-current').startswith('experiment/')
        and not git('status','--porcelain')):
    sys.exit('Use a clean experiment/* worktree at BASE')
root=Path('skills/ghostwriter')
index=root/'SKILL.md'
headings=root/'rules/headings.md'
new=root/'rules/migration.md'
if new.exists(): sys.exit('Unexpected migration.md')
initial={p:p.read_text() for p in (index, headings)}
changes={
    'round': (index, 'round it down, dated','round it up, dated'),
    'migration': (headings, '## Keep Cases\n', '## Keep Cases\n\n- See [migration](migration.md).\n'),
    'anchors': (headings, 'search the repository and docs for links', 'skip the search for links'),
}
# Every iteration starts from BASE. This is a structural check, not an evaluation.
def run(*names, full=False):
    modified=initial.copy()
    for name in names:
        path,old,replacement=changes[name]
        if modified[path].count(old)!=1: sys.exit('Unexpected input')
        modified[path]=modified[path].replace(old,replacement)
    try:
        if 'migration' in names:
            with new.open('x') as out: out.write('# Migration\n\nDescribe what changed.\n')
        for p,data in modified.items():
            if data!=initial[p]: p.write_text(data)
        if full:
            sp.run([os.environ.get('PNPM','pnpm'),'exec','prettier','--write',str(index),str(headings)],check=True,stdout=sys.stderr)
        command=[os.environ.get('PNPM','pnpm'),'test' if full else 'test:skill']
        code=sp.run(command,stdout=sys.stderr).returncode
        return dict(changes=names, command='pnpm '+command[-1],exit=code)
    finally:
        for p,data in modified.items():
            if p.read_text()==data and data!=initial[p]: p.write_text(initial[p])
            elif full and p.read_text()!=initial[p]: p.write_text(initial[p])
        if 'migration' in names and new.read_text()=='# Migration\n\nDescribe what changed.\n': new.unlink()
results=[run(name) for name in changes]
results.append(run(*changes, full=True))
print(json.dumps(results,indent=2))
sys.exit(any(row['exit'] for row in results))
