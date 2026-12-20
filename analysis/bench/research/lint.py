#!/usr/bin/env python3
"""Compare alerts on unedited drafts and purpose-built controls, never on instructions."""
from pathlib import Path
import csv
import hashlib
import json
import subprocess
import sys

ids = [1, 4, 6, 7, 12, 15, 18, 33, 34, 35]
# A and B differ by one substantive fact. A matches the stipulated source.
controls = {
    'bound-a': 'Skip files larger than 50 MB.',
    'bound-b': 'Skip files at least 50 MB in size.',
    'force-a': 'You may skip this step.',
    'force-b': 'You must skip this step.',
    'version-a': 'Install Node.js 18 or later.',
    'version-b': 'Install Node.js 16 or later.',
    'conclusion-a': 'We saw 40 errors in 400 requests, then 20 in 100. The error rate rose.',
    'conclusion-b': 'We saw 40 errors in 400 requests, then 20 in 100. The error rate fell.',
    'condition-a': 'Restart only if the queue stays above 5,000 for 10 minutes.',
    'condition-b': 'Restart if the queue stays above 5,000 for 10 minutes.',
    'negation-a': 'You cannot undo an import.',
    'negation-b': 'You can undo an import.',
    'locator': 'In order to start, basically run the the tests.',
    'literal': 'Print `In order to start, basically run the the tests.`',
    'term': 'The service supports eventual consistency and passive voice detection.',
    'unknown': 'Registry credentials are rotated every 90 days.',
    'status': 'The connection is closed.',
    'command': 'Run `deploy --only api`.',
    'modal': 'This may be the only affected region.',
    'limit': 'Retry only once.',
    'focus': 'Only the primary can accept writes.',
}
tasks = json.loads(Path(sys.argv[1]).read_text(encoding='utf-8'))['evals']
drafts = {}
for task in tasks:
    if task['split'] != 'dev' or task['id'] not in ids:
        continue
    before, draft, after = task['prompt'].split('\n---')
    assert not after.strip()
    drafts[f"{task['id']:02}-{task['name']}"] = draft.strip()
assert len(drafts) == len(ids)
docs = drafts | controls
contrast = list(csv.DictReader(Path(__file__).with_name('contrast.csv').read_text().splitlines()))
assert len({c['family'] for c in contrast}) == 20
variants = ['source', 'broken', 'paraphrase']
docs.update({f"probe-{c['family']}-{v}":c[v] for c in contrast for v in variants})
Path('drafts').mkdir(exist_ok=True)
for name, content in docs.items():
    Path('drafts', name + '.md').write_text(content+'\n',encoding='utf-8')
files = ['drafts/'+n+'.md' for n in sorted(docs)]
Path('.vale.ini').write_text('''StylesPath = styles
MinAlertLevel = suggestion
[*.md]
BasedOnStyles = write-good, Microsoft
write-good.E-Prime = NO
''')
Path('.textlintrc.json').write_text('{"rules":{"write-good":true}}\n')
def run(cmd):
    proc = subprocess.run(cmd + files, stdout=subprocess.PIPE, text=True)
    if proc.returncode not in (0, 1):
        proc.check_returncode()
    return json.loads(proc.stdout)

vale = run(['./vale','--config=.vale.ini','--output=JSON'])
tl = run(['node_modules/.bin/textlint','--format','json','--config','.textlintrc.json'])
rows = []
for path, alerts in vale.items():
    for a in alerts or ():
        style, rule = a['Check'].split('.',1)
        rows.append((Path(path).stem,'Vale/'+style,a['Line'],a['Span'][0],rule,a['Match']))
for f in tl:
    for a in f['messages']:
        assert a['ruleId']=='write-good' and not a.get('fatal')
        rows.append((Path(f['filePath']).stem,'textlint/write-good',a['line'],a['column'],a['ruleId'],a['message']))
tools = ['Vale/write-good','textlint/write-good','Vale/Microsoft']
def table(name, header, body):
    with open(name, 'w', newline='',encoding='utf-8') as out:
        writer = csv.writer(out,lineterminator='\n')
        writer.writerow(header)
        writer.writerows(body)
table('alerts.csv',['id','tool','line','column','rule','match_or_message'],sorted(rows))
table('counts.csv',['id',*tools,'sha256'],((n,*(sum(row[:2]==(n,t) for row in rows) for t in tools),
    hashlib.sha256(Path('drafts', n+'.md').read_bytes()).hexdigest()) for n in sorted(docs)))

summary = []
for c in contrast:
    for tool in tools:
        count = [sum(r[:2] == ('probe-'+c['family']+'-'+v,tool) for r in rows) for v in variants]
        summary.append([c['family'],tool,*count,count[1]-count[0],count[2]-count[0]])
table('delta.csv',['family','tool',*variants,'broken_minus_source','paraphrase_minus_source'],summary)
