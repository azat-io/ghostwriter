// Run from a clean, dependency-installed BASE checkout. No model or network.
import { createRequire } from 'node:module'
import { resolve, join } from 'node:path'
import { mkdtempSync, mkdirSync, writeFileSync, rmSync } from 'node:fs'
import { strict as assert } from 'node:assert'
const local = createRequire(resolve('package.json'))
const { default: GithubSlugger } = await import(local.resolve('github-slugger'))
const { validateSkill } = await import(resolve('scripts/lib/validate-skill.js'))
const { readSuite } = await import(resolve('scripts/lib/evaluation/read-suite.js'))
const probes = await readSuite(new URL('probes.json', import.meta.url))
const sandbox = mkdtempSync(resolve('.rule-check-'))
const root = join(sandbox, 'ghostwriter')
mkdirSync(join(root, 'rules'), { recursive: true })
const file = join(root, 'rules/page.md')
const results = []
function checkPage(parts, link, remove = false) {
  const slugger = new GithubSlugger()
  let anchors = {}
  const body = parts.map(([id, text]) => {
    anchors[id] = '#' + slugger.slug(text)
    return '## ' + text + '\n\n' + id + '\n'
  })
  writeFileSync(join(root, 'SKILL.md'),
    '---\nname: ghostwriter\ndescription: Probe a page.\n---\n\n# Probe\n\n' +
    (remove ? '' : '[Windows](rules/page.md' + link + ')\n'))
  writeFileSync(file, body.join('\n'))
  return anchors
}
try {
  const cases = {
    base: [['Linux','Setup'],['Windows','Setup']],
    rename: [['Linux','Install Linux'],['Windows','Setup']],
    swap: [['Windows','Setup'],['Linux','Setup']],
    repair: [['Windows','Setup'],['Linux','Setup']],
    orphan: [['Linux','Setup'],['Windows','Setup']],
  }
  for (const [id, parts] of Object.entries(cases)) {
    const link = id === 'repair' ? '#setup' : '#setup-1'
    const anchors = checkPage(parts, link, id === 'orphan')
    const { errors } = await validateSkill(root)
    const target = id === 'orphan' ? null : Object.keys(anchors).find(k => anchors[k] === link) ?? null
    results.push({ id, parts, anchors, link: id === 'orphan' ? null : link, target,
      messages: errors.map(e => e.message) })
  }
  assert.deepEqual(results.map(c => c.messages.length), [0, 1, 0, 0, 1])
  assert.deepEqual(results.map(c => c.target), ['Windows', null, 'Linux', 'Windows', null])
  console.log(JSON.stringify({ probes: probes.length, results }, null, 2))
} finally {
  rmSync(sandbox, { recursive: true })
}
