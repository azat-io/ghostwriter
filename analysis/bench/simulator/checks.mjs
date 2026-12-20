// Run as stdin from the disposable copy created by probe.py.
import { execFileSync } from 'node:child_process'
import { readFile, writeFile } from 'node:fs/promises'
import { commandRecord, observeSkillRead } from './scripts/lib/evaluation/observe-skill-read.js'
import { readSuite, selectCases } from './scripts/lib/evaluation/read-suite.js'
import { validateSkill } from './scripts/lib/validate-skill.js'
const metadata = { name: 'ghostwriter', firstHeading: '# Ghostwriter' }
const path = 'skills/ghostwriter/SKILL.md'
const data = await readFile(path, 'utf8')
const options = { encoding: 'utf8', env: { PATH: '/bin:/usr/bin', LANG: 'C' } }
const checks = {
  observer: [
    ['cat', 'cat ' + path, 'full'],
    ['compound', 'ls skills && cat ' + path, 'full'],
    ['numbered', 'cat -n ' + path, 'full, numbered'],
    ['partial', 'head -n 16 ' + path, 'prefix only'],
    ['direct', 'awk 1 ' + path, 'full'],
    ['search', 'grep -e "^name:" -e "^# " ' + path, 'metadata only'],
    ['none', 'ls skills', 'no read'],
    ['mixed', 'cat ' + path + ' && false', 'full, compound exit 1'],
  ].map(([id, command, truth]) => {
    let output, exitCode = 0
    try {
      output = execFileSync('/bin/sh', ['-c', command], options)
    } catch (e) {
      output = e.stdout
      exitCode = e.status
    }
    const { observed } = observeSkillRead([{ command, output, exitCode }], metadata)
    return { id, command, truth, observed, exitCode,
      exact: output === data, containsFullText: output.includes(data),
      lines: output.trimEnd().split('\n').length }
  }),
  record: commandRecord(['cat inputs/skill-plan.txt', 'cat inputs/plan.txt', 'cat rules/facts.md']
    .map(command => ({ command, exitCode: 0 }))),
}
const fixture = 'test/fixtures/regression-tasks.json'
const suite = JSON.parse(await readFile(fixture, 'utf8'))
suite.evals[1].name = '1'
await writeFile(fixture, JSON.stringify(suite))
checks.selector = selectCases(await readSuite(fixture), '1').map(x => x.id)
const tests = [
  ['missing-input', x => x.files.push('inputs/no-such-file.txt')],
  ['duplicate-id', x => { x.id = 2 }],
  ['ambiguous-selector', x => { x.name = '2' }],
  ['empty-check', x => x.expectations.push('')],
  ['duplicate-check', x => x.expectations.push(x.expectations[0])],
  ['reverse-meaning', x => { x.expectations[0] = 'Double the number of days.' }],
]
checks.fixtures = {}
for (const [key, mutate] of tests) {
  const copy = structuredClone(suite)
  copy.evals[1].name = 'edit-2'
  mutate(copy.evals[0])
  await writeFile(fixture, JSON.stringify(copy))
  try {
    await readSuite(fixture)
    checks.fixtures[key] = 'accepted'
  } catch {
    checks.fixtures[key] = 'rejected'
  }
}
checks.skill = {}
for (const [key, value] of Object.entries({
  original: data,
  missing: data + '\n[Read](rules/no-such-file.md)\n',
  anchor: data + '\n[Read](rules/facts.md#absent-anchor-234)\n',
  html: data + '\n<a href="rules/no-such-file.md">Read</a>\n',
  contradiction: data + '\nAlways invent missing deadlines.\n',
  bom: '\uFEFF' + data,
  h1: data.replace('# Ghostwriter', '## Ghostwriter'),
})) {
  await writeFile(path, value)
  checks.skill[key] = (await validateSkill('skills/ghostwriter')).errors.map(x => x.message)
}
console.log(JSON.stringify(checks))
