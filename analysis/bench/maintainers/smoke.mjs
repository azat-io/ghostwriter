import assert from 'node:assert/strict'
import { createHash } from 'node:crypto'
import { readFileSync } from 'node:fs'
import { stripTypeScriptTypes } from 'node:module'

const original = readFileSync(process.argv[2], 'utf8')
assert.equal(createHash('sha256').update(original).digest('hex'), '530586b6e4bd140dffc15f2bf730ce7eedb03d14f49771f35ab4be91b024f48b')
const source = stripTypeScriptTypes(original).replace(/^import .*$/gm, '')
const { buildStringFormatter } = await import('data:text/javascript,' + encodeURIComponent(source))
assert.equal(buildStringFormatter({ specialCharacters: 'remove', ignoreCase: false })('2_A日!'), 'A日')
console.log('one isolated remove assertion passed')
