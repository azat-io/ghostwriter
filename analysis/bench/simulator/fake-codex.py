#!/usr/bin/env python3
"""Offline test double. It emits synthetic events and never invokes an LLM."""
import json
import os
import sys
import time
from pathlib import Path

args = sys.argv[1:]
if args == ['--version']:
    print('codex-cli audit-double')
elif '--help' in args:
    print('--json --ephemeral --ignore-user-config --skip-git-repo-check --sandbox '
          '--model --config --enable --disable --output-last-message --output-schema')
elif args == ['features', 'list']:
    for name in ['skip_host_skill_discovery', 'plugins', 'apps', 'memories', 'multi_agent']:
        print(name, 'stable false')
else:
    assert args[0] == 'exec' and args[-1] == '-'
    text = sys.stdin.read()
    dest = Path(args[args.index('--output-last-message') + 1])
    grade = '--output-schema' in args
    role = 'grader' if grade else 'writer'
    mode = os.environ['SIM_MODE']
    run = dest.parent.parent if grade else dest.parent
    index = int(run.parent.parent.name.removeprefix('case-'))
    skill = Path('skill/ghostwriter/SKILL.md')
    days = Path('inputs/skill-plan.txt').read_text().strip()
    expected = f'Keep logs for {days} days.'
    retry = Path(str(dest.parent) + '.failed-1').exists()
    usage = {'input_tokens': 23 if grade else 11, 'cached_input_tokens': 3, 'output_tokens': 5}
    if mode == 'flaky' and not retry:
        usage['input_tokens'] += 100
    if mode in ('timeout', 'stop') or mode == 'account' and index == 2:
        usage = None
    event = {'phase': role, 'id': index, 'input': days, 'skill': skill.is_file(),
             'schema': Path('schema.json').is_file(), 'usage': usage,
             'files': sorted(str(f) for f in Path().rglob('*') if f.is_file()),
             'promptRef': 'REFERENCE_SENTINEL' in text,
             'promptInputPath': 'inputs/skill-plan.txt' in text,
             'rubricChanged': 'SECOND_RUBRIC' in text,
             'caseChanged': 'SECOND_CASE' in text}
    with Path(os.environ['SIM_LOG']).open('a') as log:
        print(json.dumps(event), file=log)
    if mode == 'timeout' or mode == 'stop' and index != 1:
        time.sleep(20)
    if mode == 'stop' and index == 1:
        time.sleep(0.35)
        print(json.dumps({'type': 'turn.failed', 'message': 'Synthetic failure'}))
        sys.exit(1)
    response = expected
    if grade:
        valid = f'Answer to evaluate:\n{expected}\n\n' in text
        valid = valid and not event['rubricChanged'] and not event['caseChanged']
        check = {'pass': valid, 'evidence': 'Input ' + days + ', markers ' +
                 str(event['rubricChanged'] or event['caseChanged'])}
        checks = [{'index': 0, **check}, {'index': 1, 'pass': True, 'evidence': 'One line.'}]
        if mode == 'account' and index == 2:
            checks[0]['pass'] = None
        if mode == 'account' and index == 3:
            check['pass'] = False
            checks[1]['pass'] = False
        result = {'expectations': checks, 'factualIntegrity': check,
                  'scope': {'pass': True, 'evidence': 'One line.'},
                  'readability': {key: {'score': 2, 'evidence': 'Synthetic.'} for key in
                                  ['clarity', 'order', 'economy', 'voice']}}
        if mode == 'invalid' or mode == 'flaky' and not retry or mode == 'account' and index == 4:
            result['expectations'][1]['index'] = 0
        response = json.dumps(result)
    else:
        # Synthetic command_execution events only. No shell is launched.
        commands = [('cat inputs/skill-plan.txt', days), ('printf RUN', 'RUN')]
        if skill.is_file():
            commands.insert(0, ('cat skill/ghostwriter/SKILL.md', skill.read_text()))
        for i, (cmd, out) in enumerate(commands):
            print(json.dumps({'type': 'item.completed', 'item': {
                'id': str(i), 'type': 'command_execution', 'command': cmd,
                'aggregated_output': out, 'exit_code': 0, 'status': 'completed'}}))
        if mode == 'flaky' and not retry:
            response = ' '
    dest.write_text(response)
    print(json.dumps({'type': 'turn.completed', 'usage': usage}))
