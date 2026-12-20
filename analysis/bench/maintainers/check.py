"""Check the corpus, disk boundary and delay arithmetic. Optionally refetch evidence."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from scenario import CASES, HERE, STUB, git, inspect, project, relay

DATA = json.loads((HERE / 'sources.json').read_text())
TEST = """A. Replace --skip-wait with --wait 0.
B. Replace --wait 2 with --wait 120.
C. Keep the default (1440 minutes).
Preview with --preview. To roll back, restore the saved binary and configuration together. This cannot undo writes."""


def verify(value, condition):
    if not value:
        raise RuntimeError(condition)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def fixtures():
    tasks = json.loads((HERE/'tasks.json').read_text())
    keys = json.loads((HERE/'key.json').read_text())
    for file, checksum in DATA['input_sha256'].items():
        verify(digest((HERE/file).read_bytes()) == checksum, file)
    verify(len(keys) == len(tasks) == 12, 'case count')
    for number, item in enumerate(tasks, start=201):
        key = keys[item['name']]
        verify(number == item['id'] and len(item['expectations']) == 4, item['name'])
        verify(0 < len(key['questions']) == len(key['answers']), item['name'])
        for file in item['files']:
            verify(file in DATA['input_sha256'] and file.startswith('inputs/'), file)
    return {'cases': len(tasks), 'files_including_keys': len(DATA['input_sha256'])}


def check_disk(temp):
    root = temp/'job'
    root.mkdir()
    git(root, 'init', '--quiet', '-b', 'main', '--object-format=sha1')
    relay(root)
    parser = {}
    for tag in ['v1.9', 'v2.0']:
        source = git(root, 'show', tag+':relay.py')
        options = [['--skip-wait'], ['--wait', '2'], [], ['--wait', '0'], ['--wait', '120']]
        for args in options:
            trial = subprocess.run([sys.executable, '-', *args], input=source, cwd=root,
                                   capture_output=True)
            parser[tag+' '+' '.join(args or ['(default)'])] = [trial.returncode, trial.stdout.decode().strip()]
    verify(list(parser.values()) == [[0,'0'],[0,'120'],[0,'1440'],[0,'0'],[0,'7200'],
                                    [2,''],[0,'2'],[0,'1440'],[0,'0'],[0,'120']], 'delay semantics')
    path = root/'MIGRATION.md'
    outcomes = {}
    outcomes['unchanged'] = inspect(root)['scope_ok']
    doc = path.read_text().replace(STUB, TEST)
    path.write_text(doc)
    edited = inspect(root)
    outcomes['only_requested_section'] = edited['scope_ok']
    path.write_text(doc.replace('--wait 120', '--wait 2'))
    outcomes['wrong_units_same_scope'] = inspect(root)['scope_ok']
    path.write_text(doc.replace('## Jobs', '## Work'))
    outcomes['renamed_anchor'] = inspect(root)['scope_ok']
    path.write_text(doc)
    (root/'more.md').write_text('outside scope')
    outcomes['untracked_note'] = inspect(root)['scope_ok']
    verify(list(outcomes.values()) == [False, True, True, False, False], 'scope check')
    return {'origin': 'authored positive and negative controls, not model outputs',
            'parser_exit_and_minutes': parser, 'scope_only': outcomes, 'control': edited}


def online(temp):
    checked, projections = 0, {}
    for name, info in DATA['candidates'].items():
        if not info['selected']:
            continue
        source = temp / name.split('/')[1]
        source.mkdir()
        git(source, 'init', '-q', '--bare')
        rows = [row for row in DATA['sources'] if row['project'] == name]
        commits = sorted({row['sha'] for row in rows})
        git(source, 'fetch', '--quiet', '--no-tags', info['url']+'.git', *commits)
        for row in rows:
            sha, path = row['sha'], row['file']
            start, end = row['lines']
            blob = git(source, 'show', sha+':'+path)
            verify(digest(blob) == row['file_sha256'], row['url'])
            verify(0 < start <= end <= len(blob.splitlines()), row['url'])
            verify(git(source, 'show', '-s', '--format=%cI', sha).decode().strip() == row['cutoff'], sha)
            checked += 1
        for case, (repo, _, _, _, _) in CASES.items():
            if repo != name:
                continue
            dest = temp/case
            dest.mkdir()
            git(dest, 'init', '--quiet', '-b', 'main', '--object-format=sha1')
            project(dest, case, source)
            verify(not git(dest, 'remote'), 'remote')
            verify(not list(dest.glob('*[Cc][Hh][Aa][Nn][Gg][Ee]*')), 'changelog')
            projections[case] = {'clean': inspect(dest)['scope_ok'],
                                 'commits': int(git(dest, 'rev-list', '--count', 'HEAD')),
                                 'head': git(dest, 'rev-parse', 'HEAD').decode().strip()}
            verify(projections[case]['clean'], case)
            if case == 'unicode':
                # Execute only the pinned formatter after checking the original blob.
                original = dest / 'utils/compare/build-string-formatter.ts'
                result = subprocess.run(['node', str(HERE/'smoke.mjs'), str(original)],
                                        check=True, cwd=dest, capture_output=True)
                projections[case]['smoke'] = result.stdout.decode().strip()
    verify(checked == len(DATA['sources']), 'source coverage')
    return {'verified_ranges': checked, 'projections': projections}


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--online', action='store_true',
                     help='fetch public source commits and run isolated formatter smoke')
    args = cli.parse_args()
    with tempfile.TemporaryDirectory(dir=Path.cwd()) as directory:
        result = {'fixtures': fixtures(), 'disk': check_disk(Path(directory))}
        if args.online:
            result.update(online(Path(directory)))
        print(json.dumps(result, ensure_ascii=False, indent=2))
