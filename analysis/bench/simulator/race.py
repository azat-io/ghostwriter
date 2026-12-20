"""Change a temporary fixture after writing and before grading, without resume."""
import argparse
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time


HERE = Path(__file__).resolve().parent
ROOT = Path.cwd()
NODE = shutil.which('node')

# The local CLI writes its answer before signalling. The test process edits
# the fixture, then lets the writer exit. No timing assumption about grading.
GATE = """
if '--output-last-message' in sys.argv and '--output-schema' not in sys.argv:
    gate = Path(os.environ['HOME'])
    (gate / 'ready').touch()
    until = time.monotonic() + 10
    while not (gate / 'done').exists():
        if time.monotonic() >= until:
            raise TimeoutError('No fixture acknowledgement')
        time.sleep(0.01)
"""


def trial(root, change):
    for name in ('skills', 'scripts'):
        shutil.copytree(ROOT / name, root / name)
    shutil.copyfile(ROOT / 'package.json', root / 'package.json')
    fixtures = root / 'test/fixtures'
    source = fixtures / 'inputs/skill-plan.txt'
    source.parent.mkdir(parents=True)
    source.write_text('7\n')
    shutil.copyfile(ROOT / 'test/rubric.md', root / 'test/rubric.md')
    case = dict(id=1, name='retention', files=['inputs/skill-plan.txt'],
                prompt='Write one sentence on log retention. Use only the attached number of days.',
                expected_output='Use the source.',
                expectations=['Use the number of days in the file.', 'Write one sentence.'])
    (fixtures / 'regression-tasks.json').write_text(json.dumps({'evals': [case]}))
    cli = root / 'bin/codex'
    cli.parent.mkdir()
    body = (HERE / 'fake-codex.py').read_text().split('\n', 1)[1]
    cli.write_text('#!' + sys.executable + '\n' + body + '\n' + GATE)
    cli.chmod(0o700)
    log = root / 'calls'
    env = dict(PATH=str(cli.parent), HOME=str(root), CODEX_HOME=str(root / '.codex'),
               LANG='C.UTF-8', TMPDIR=str(root), SIM_MODE='ok', SIM_LOG=str(log))
    args = [NODE, 'scripts/run-evaluations.js', '--case', '1', '--variant', 'current',
            '--model', 'local-writer', '--grade', '--grader-model', 'local-grader',
            '--output', str(root / 'out'), '--jobs', '1', '--retries', '0', '--timeout', '15']
    with subprocess.Popen(args, cwd=root, env=env, stdout=subprocess.DEVNULL) as proc:
        until = time.monotonic() + 20
        while not (root / 'ready').exists():
            if proc.poll() is not None or time.monotonic() >= until:
                raise RuntimeError('Writer did not reach the synchronization point')
            time.sleep(0.01)
        if change:
            source.write_text('14\n')
        (root / 'done').touch()
        status = proc.wait(timeout=30)
    calls = [json.loads(line) for line in log.read_text().splitlines()]
    if [e['phase'] for e in calls] != ['writer', 'grader']:
        raise RuntimeError('Expected one writer and one grader')
    path = root / 'out/case-1/current/run-1/result.json'
    result = json.loads(path.read_text())
    passed = result['grade']['pass']
    if (calls[0]['input'] != '7' or result['response'] != 'Keep logs for 7 days.'
            or status != int(not passed) or passed != (calls[1]['input'] == '7')):
        raise RuntimeError('Unexpected response or grade from the double')
    return dict(change=change, writer=calls[0]['input'], grader=calls[1]['input'],
                answer=result['response'], passed=passed, runnerExit=status)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='Fail if the grader sees different bytes')
    args = parser.parse_args()
    if not NODE or not (ROOT / 'node_modules/yaml').exists():
        parser.error('Run from the project root after pnpm install --frozen-lockfile')
    work = ROOT / '.eval-results'
    work.mkdir(exist_ok=True)
    for change in (False, True):
        with tempfile.TemporaryDirectory(dir=work) as temp:
            row = trial(Path(temp), change)
        print(json.dumps(row))
        if not row['passed'] and (not change or args.check):
            return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
