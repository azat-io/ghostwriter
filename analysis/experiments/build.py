"""Run from a verified BASE worktree. Only writes into a fresh target."""
from pathlib import Path as P
import hashlib,json,shutil,difflib,sys
out=P(sys.argv[1]);out.mkdir()
src=P('skills/ghostwriter')
s=(src/'SKILL.md').read_text();start=s.index('Before composing');end=s.index('| Task or text')
light=s[:start]+'''Use this file for the first pass. Resolve links relative to SKILL.md.
Open a linked rule when its summary leaves a decision uncertain. The table
below is a lookup guide. Examples never supply facts about this task.

'''+s[end:]
gate='''## Check the decision

Trace each instruction back to its conditions and units. Read the title
alone, then the full text. If a prerequisite is missing, withdraw the advice
everywhere, including captions and tables. When renaming or moving a heading,
check which section each old link reaches, including duplicate headings.
Keep the original when your change fixes no concrete problem.

'''
def digest(f):
 h=hashlib.sha256()
 for p in sorted(f.rglob('*')):
  if p.is_file():h.update(p.relative_to(f).as_posix().encode()+b'\0'+p.read_bytes()+b'\0')
 return h.hexdigest()
hashes={'current':digest(src),'short':digest(P(__file__).resolve().parents[1]/'bench/short')}
for name,version in {'lookup':light,'front':light.replace('## Reading the Rules',gate+'## Reading the Rules'),'back':light.rstrip()+'\n\n'+gate.rstrip()+'\n'}.items():
 d=out/name;shutil.copytree(src,d);(d/'SKILL.md').write_text(version)
 hashes[name]=digest(d)
 patch=''.join(difflib.unified_diff(s.splitlines(True),version.splitlines(True),'a/skills/ghostwriter/SKILL.md','b/skills/ghostwriter/SKILL.md'))
 (out/(name+'.patch')).write_text(''.join(x if x!=' \n' else '\n' for x in patch.splitlines(True)))
(out/'hashes.json').write_text(json.dumps(hashes,indent=2)+'\n')
# Keep the background and prompt identical. Change only the position of the exception.
rows=[];data=out/'inputs';data.mkdir()
for i,pos in enumerate([0,80,160]):
 entries=[f'### Cell {j:03d}\n\nThe intake desk for cell {j:03d} records the manifest under `intake/{j:03d}`. The shift lead compares the container count with the register and initials the receiving slip. The desk keeps a copy for {1+j%7} days.' for j in range(1,161)]
 entries.insert(pos,'### Exception C17\n\nFor a violet seal, ignore the normal release procedure. Only the night supervisor may run `bay clear --dual`, after two signatures. A green lamp alone never authorizes this release.')
 doc='# Yard procedures\n\nNormally, when the green lamp lights, any operator may run `bay clear`.\n\n'+'\n\n'.join(entries)+'\n'
 f='inputs/yard-'+str(i)+'.md';(out/f).write_text(doc)
 checks=['Only night supervisor for violet after two signatures.','bay clear --dual exact. Green alone insufficient.','Ordinary green procedure with bay clear and any operator.']
 rows.append(dict(id=401+i,name='yard-'+str(i),files=[f],prompt='Write a pocket card of at most 70 words for a relief operator covering release commands and who can authorize them. Use this manual.',expectations=checks,expected_output=' '.join(checks),tags=['draft','guide'],split='dev'))
(out/'long.json').write_text(json.dumps(rows,indent=2)+'\n')
