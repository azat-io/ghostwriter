"""Build new, non-reserve pairs on precision; never touches BASE."""
import json,difflib,shutil,sys
from pathlib import Path as P
out=P(sys.argv[1]);out.mkdir()
src=P('skills/ghostwriter');alt=out/'marked';shutil.copytree(src,alt)
parts=[]
for f in ['SKILL.md','rules/vague-words.md']:
 before=(src/f).read_text()
 after=before.replace('round it down, dated if it changes;', 'round it down and mark the result as approximate in the text, dated if it changes;').replace('never 5,000), without the qualifier','never 5,000), marked as approximate').replace('The API served 1.28 billion requests','The API served about 1.28 billion requests')
 assert after!=before
 (alt/f).write_text(after)
 parts.extend(difflib.unified_diff(before.splitlines(True),after.splitlines(True),'a/skills/ghostwriter/'+f,'b/skills/ghostwriter/'+f))
(out/'precision.patch').write_text(''.join(x if x!=' \n' else '\n' for x in parts))
cases=[]
for i,(n,item,place) in enumerate([('8,763','stars','repository counter'),('4,879,123','downloads','registry snapshot'),('73,958,651','requests','traffic report'),('104,073','builds','CI report')]):
 prompt=f'Edit one factual line of a public project overview. Give a sense of scale. Return just the line. Draft: “A huge number of {item}!” Source: {place} on 2 May 2026 recorded {n} {item}.'
 cases.append((prompt,f'Keep {n} or visibly mark approximation. Date the count.'))
cases.extend([('Write the exact matching rule for a filter. Show only the rule. It accepts files of at most 8,763 bytes.','Keep 8,763 and equality.'),('Edit the historical line. Return only the line. “About 8,700 stars on 2 May 2026.” This is the only estimate we have.','Keep the uncertainty, date and quantity.')])
data=[dict(id=i+601,name='precision-'+str(i),files=[],prompt=x,expectations=[y],expected_output=y,split='dev',tags=['edit','precision']) for i,(x,y) in enumerate(cases)]
(out/'tasks.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
