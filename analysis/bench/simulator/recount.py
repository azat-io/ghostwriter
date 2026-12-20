"""Rebuild counters from compact synthetic records, without importing the runner."""
import json
import sys
from pathlib import Path


def counters(values, total):
    return dict(total=total, passed=values.count(True), failed=values.count(False),
                notAssessed=values.count(None), missing=total-len(values))


def recount(series):
    records = series['records']
    plan = series['planned']
    grades = [x['grade'] for x in records if x.get('grade') and x['status'] == 'completed']
    facts = [g['factualIntegrity']['pass'] for g in grades]
    scope = [g['scope']['pass'] for g in grades]
    checks = [v['pass'] for g in grades for v in g['expectations']]
    passed = failed = 0
    for g in grades:
        required = [g['factualIntegrity']['pass'], g['scope']['pass']]
        required.extend(v['pass'] for v in g['expectations'])
        passed += all(required)
        failed += False in required
    n = plan['runs']
    t = plan['expectations']
    assert len(records) + len(series['skipped']) == n
    return dict(passed=passed, selected=n, qualityFailed=failed, graded=len(grades),
                total=len(records), failed=len(records)-passed,
                passRate=passed/n if grades else None,
                gradingErrors=sum(x['status'] == 'grading_failed' for x in records),
                infrastructureErrors=sum(x['status'] not in ['grading_failed', 'completed']
                                         for x in records),
                failedAttempts=sum(len(x['failedAttempts']) for x in records),
                factualIntegrity=counters(facts, n), scope=counters(scope, n),
                expectations=dict(**counters(checks, t), unknownTotalRuns=0,
                                  passRate=checks.count(True)/t if grades else None,
                                  coverage=len(checks)/t,
                                  availablePassRate=checks.count(True)/len(checks) if checks else None))


def totals(attempts):
    result = {}
    for role in ['writer', 'grader']:
        events = [e['usage'] for e in attempts if e['phase'] == role]
        reported = [u for u in events if u is not None]
        result[role] = {'calls': len(events), 'missing': len(events)-len(reported),
                        **{key: sum(u[key] for u in reported)
                           for key in ['input_tokens', 'cached_input_tokens', 'output_tokens']}}
    return result


if __name__ == '__main__':
    p = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).with_name('observations.json')
    data = json.loads(p.read_text())
    for key, series in data['ledger'].items():
        actual = recount(series)
        for name, value in actual.items():
            assert series['summary'][name] == value, (key, name, value, series['summary'][name])
        print(key, 'matched', len(actual), 'fields')
        print('  all calls', totals(series['calls']))
        print('  summary input samples', series['summary']['inputTokens'],
              series['summary']['grader']['inputTokens'])
