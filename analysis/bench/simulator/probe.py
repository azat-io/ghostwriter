#!/usr/bin/env python3
"""From a clean BASE experiment worktree, run the real runner against a local stub."""
import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from recount import recount, totals

HERE = Path(__file__).resolve().parent
ROOT = Path.cwd()
parser = argparse.ArgumentParser()
parser.add_argument('--out', type=Path, help='Write sanitized JSON to a new path')
parser.add_argument('--check', action='store_true', help='Fail on unmet proposed contracts')
opts = parser.parse_args()
node = shutil.which('node')
assert node and (ROOT / 'node_modules/yaml').exists(), 'Run pnpm install --frozen-lockfile first'
work = ROOT / '.eval-results'
work.mkdir(exist_ok=True)
tmp = tempfile.TemporaryDirectory(dir=work)
root = Path(tmp.name)
bin_dir = root / 'bin'
bin_dir.mkdir()
# Neither the host CLI nor the host profile is reachable by name in this subprocess.
(bin_dir / 'codex').write_text('#!' + sys.executable + '\n' +
                               (HERE / 'fake-codex.py').read_text().split('\n', 1)[1])
(bin_dir / 'codex').chmod(0o700)
env = dict(PATH=str(bin_dir), HOME=str(root), CODEX_HOME=str(root / '.codex'),
           TMPDIR=str(root), LANG='C.UTF-8', SIM_LOG=str(root / 'calls'))
for name in ['scripts', 'skills']:
    shutil.copytree(ROOT / name, root / name)
shutil.copyfile(ROOT / 'package.json', root / 'package.json')
fixtures = root / 'test/fixtures'
(fixtures / 'inputs').mkdir(parents=True)
rubric = root / 'test/rubric.md'
shutil.copyfile(ROOT / 'test/rubric.md', rubric)
source = fixtures / 'inputs/skill-plan.txt'
source.write_text('7\n')
suite = fixtures / 'regression-tasks.json'
case = dict(prompt='Write one sentence on log retention. Use only the attached number of days.',
            files=['inputs/skill-plan.txt'], expected_output='REFERENCE_SENTINEL Use the source.',
            expectations=['Use the number of days in the file.', 'Write one sentence.'])
suite.write_text(json.dumps({'evals': [dict(case, id=n, name=f'edit-{n}') for n in range(1, 6)]}))
log = root / 'calls'
log.touch()
results = {'ledger': {}, 'resume': {}, 'base': subprocess.check_output(
    ['git', 'rev-parse', 'HEAD'], text=True).strip(), 'case': case,
    'node': subprocess.check_output([node, '--version'], text=True).strip()}


def read(p):
    return json.loads(p.read_text())


def invoke(args, mode='ok'):
    proc = subprocess.run([node, 'scripts/run-evaluations.js', *args], cwd=root,
                          env=dict(env, SIM_MODE=mode), capture_output=True, text=True, timeout=35)
    if proc.returncode not in (0, 1):
        raise RuntimeError(proc.stderr)
    return proc


def start(name, mode='ok', count=1, jobs=1, retries=0, variant='current'):
    out = root / name
    proc = invoke(['--case', ','.join(str(i) for i in range(1, count+1)),
                   '--variant', variant, '--model', 'sim-writer', '--grade',
                   '--grader-model', 'sim-grader', '--output', str(out),
                   '--jobs', str(jobs), '--retries', str(retries),
                   '--timeout', '1' if mode == 'timeout' else '8'], mode)
    assert (out / 'summary.json').exists(), proc.stderr
    return out, proc.returncode


def calls():
    return [json.loads(line) for line in log.read_text().splitlines()]


def result_file(out, variant='current'):
    return out / ('case-1/' + variant + '/run-1/result.json')


def batch(name, mode, count=1, jobs=1, retries=0):
    first = len(calls())
    out, status = start(name, mode, count, jobs, retries)
    summary = read(out / 'summary.json')
    extract = summary['variants']['current']
    for phase in [extract, extract['grader']]:
        del phase['durationMs']
    records = []
    for f in sorted(out.glob('case-*/current/run-1/result.json')):
        item = read(f)
        clean = {k: item[k] for k in ['caseId', 'repeat', 'variant', 'status', 'expectationCount']}
        for k in ['usage', 'grade', 'writerStatus']:
            if k in item:
                clean[k] = item[k]
        clean['failedAttempts'] = [{k: a.get(k) for k in ['phase', 'status', 'artifacts', 'usage']}
                                   for a in item['failedAttempts']]
        if 'gradingRun' in item:
            g = item['gradingRun']
            clean['gradingRun'] = dict(status=g['status'], usage=g['usage'], error=bool(g['error']))
        records.append(clean)
    events = calls()[first:]
    ledger = dict(records=records, exit=status, jobs=jobs,
                  skipped=[x['caseId'] for x in read(out / 'skipped.json')],
                  planned=read(out / 'manifest.json')['planned']['current'], summary=extract,
                  calls=sorted([{k: e[k] for k in ['phase', 'id', 'usage']} for e in events],
                               key=lambda e: (e['id'], e['phase'])))
    for k, val in recount(ledger).items():
        assert extract[k] == val, (k, extract[k], val)
    results['ledger'][name] = ledger
    return out


def compare_versions():
    first = len(calls())
    clean, code = start('clean', variant='current,none')
    assert code == 0
    manifest = read(clean / 'manifest.json')
    results['hashes'] = {
        'skillRunnerFingerprint': manifest['snapshots']['current']['sha256'],
        'suite': manifest['suiteSha256'], 'input': hashlib.sha256(source.read_bytes()).hexdigest(),
        'rubric': hashlib.sha256(rubric.read_bytes()).hexdigest(), 'runnerPatch': None,
        'simulator': {f.name: hashlib.sha256(f.read_bytes()).hexdigest()
                      for f in sorted(HERE.iterdir()) if f.suffix in ['.py', '.mjs']}}
    events = calls()[first:]
    assert [(e['phase'], e['skill'], e['schema']) for e in events] == [
        ('writer', True, False), ('grader', False, True),
        ('writer', False, False), ('grader', False, True)]
    assert [e['promptRef'] for e in events] == [False, True, False, True]
    assert all(e['input'] == '7' for e in events)
    for event in events:
        event['nFiles'] = len(event['files'])
        event['files'] = [f for f in event['files'] if '/rules/' not in f]
    prompts = {}
    for variant in ['current', 'none']:
        run = result_file(clean, variant).parent
        for phase, d in [('writer', run), ('grader', run / 'grading')]:
            raw = (d / 'prompt.txt').read_text()
            prompts[variant + '-' + phase] = {
                'sha256': hashlib.sha256(raw.encode()).hexdigest(),
                'text': raw.replace(rubric.read_text(), '<BASE:test/rubric.md>')}
    assert prompts['current-grader'] == prompts['none-grader']
    results['isolation'] = dict(calls=events, prompts=prompts)
    return clean


baseline = compare_versions()
invalid = batch('invalid', 'invalid')
assert read(result_file(invalid))['status'] == 'grading_failed'
for kind in ['control', 'live-input', 'saved-snapshot', 'source-skill', 'live-rubric',
             'saved-rubric', 'saved-cases', 'suite', 'partial', 'truncated', 'swapped']:
    out = root / ('copy-' + kind)
    shutil.copytree(invalid if kind != 'swapped' else baseline, out)
    record = result_file(out)
    targets = {'live-input': source, 'saved-snapshot': out / 'snapshots/current/ghostwriter/SKILL.md',
               'source-skill': root / 'skills/ghostwriter/SKILL.md', 'live-rubric': rubric,
               'saved-rubric': out / 'rubric.md', 'suite': suite}
    if kind in targets:
        target = targets[kind]
        old = target.read_text()
        target.write_text('14\n' if kind == 'live-input' else old + ('\n' if kind == 'suite' else '\nSECOND_RUBRIC\n'))
    elif kind == 'saved-cases':
        cases = read(out / 'cases.json')
        cases[0]['prompt'] += ' SECOND_CASE'
        (out / 'cases.json').write_text(json.dumps(cases))
    elif kind == 'partial':
        # Model a crash before the atomic rename. A writer response exists on disk.
        record.rename(record.with_suffix('.json.tmp'))
    elif kind == 'truncated':
        record.write_text('{"status":')
    elif kind == 'swapped':
        # Ordinary bookkeeping error when assembling or restoring result directories.
        shutil.copyfile(result_file(out, 'none'), record)
    first = len(calls())
    plan = invoke(['--resume', str(out), '--dry-run'])
    proc = invoke(['--resume', str(out), '--retries', '0'])
    events = calls()[first:]
    row = dict(exit=proc.returncode, dryExit=plan.returncode,
               planned=json.loads(plan.stdout)['plannedModelCalls'] if not plan.returncode else None,
               phases=[e['phase'] for e in events], regradedInput=[e['input'] for e in events],
               original='Keep logs for 7 days.')
    if plan.returncode:
        row['rejection'] = proc.stderr.strip().replace(str(root), '<temp>')
    else:
        x = read(record)
        v = read(out / 'summary.json')['variants']
        row.update(grade=x['grade']['pass'], response=x['response'],
                   passedByVariant={k: f"{s['passed']}/{s['selected']}" for k, s in v.items()},
                   failedAttempts=[{k: a.get(k) for k in ['phase','status','usage','artifacts']}
                                   for a in x['failedAttempts']])
    results['resume'][kind] = row
    if kind in targets:
        target.write_text(old)
    print('resume', kind, row['exit'], row['phases'], row.get('grade', 'rejected'))

for jobs in [1, 2]:
    batch('jobs-' + str(jobs), 'ok', 3, jobs)
    batch('stop-' + str(jobs), 'stop', 4, jobs)
batch('account', 'account', 5)
batch('timeout', 'timeout', 2)
batch('flaky', 'flaky', retries=1)
assert results['ledger']['jobs-1']['summary'] == results['ledger']['jobs-2']['summary']
assert results['ledger']['timeout']['records'][0]['status'] == 'timeout'
assert totals(results['ledger']['flaky']['calls'])['writer']['input_tokens'] == 122
trace = subprocess.check_output([node, '--input-type=module', '-'],
                                input=(HERE / 'checks.mjs').read_text(), text=True, env=env, cwd=root)
results['checks'] = json.loads(trace)
print('Observer', [(x['id'], x['observed']) for x in results['checks']['observer']])
print('Ledger', list(results['ledger']))
if opts.out:
    with opts.out.open('x') as target:
        json.dump(results, target, indent=2, ensure_ascii=False)
        target.write('\n')
tmp.cleanup()
if opts.check:
    r = results['resume']
    c = results['checks']
    contracts = {
        'one source for writer and grader': r['live-input']['dryExit'] or r['live-input'].get('grade'),
        'saved rubric integrity': r['saved-rubric']['dryExit'],
        'saved prompt integrity': r['saved-cases']['dryExit'],
        'result identity': r['swapped']['dryExit'],
        'input command retained': 'inputs/skill-plan.txt' in c['record'],
        'ambiguous selector rejected': c['selector'] != [1, 2],
        'composite read retained or flagged': c['observer'][1]['observed'] is not False,
    }
    for name, passed in contracts.items():
        print('OK' if passed else 'FAIL', name)
    sys.exit(int(not all(contracts.values())))
