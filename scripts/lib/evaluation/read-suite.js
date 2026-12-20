import { readFile, realpath, stat } from 'node:fs/promises'
import path from 'node:path'

const CASE_ID = /^[\w-]+$/u
const CASE_NAME = /^[-0-9a-z]+$/u

export async function readSuite(filename, kind = 'regression') {
  let data = JSON.parse(await readFile(filename, 'utf8'))
  // cspell:disable-next-line
  let cases = kind === 'triggers' ? data.queries : data.evals
  if (!Array.isArray(cases) || cases.length === 0) {
    throw new Error('The suite must contain a nonempty list of cases')
  }
  let ids = new Set()
  let names = new Set()
  for (let item of cases) {
    let id = String(item.id ?? '')
    if (
      !id ||
      (typeof item.id !== 'string' && !Number.isSafeInteger(item.id)) ||
      !CASE_ID.test(id) ||
      ids.has(id)
    ) {
      throw new Error(`Missing, unsafe, or duplicate case id: ${id}`)
    }
    ids.add(id)
    if (typeof item.prompt !== 'string' || !item.prompt.trim()) {
      throw new Error(`Case ${id} needs a prompt`)
    }
    if (item.name !== undefined) {
      if (
        typeof item.name !== 'string' ||
        !CASE_NAME.test(item.name) ||
        names.has(item.name)
      ) {
        throw new Error(`Invalid or duplicate case name: ${item.name}`)
      }
      names.add(item.name)
    }
    if (item.split !== undefined && !['holdout', 'dev'].includes(item.split)) {
      throw new Error(`Invalid split in case ${id}`)
    }
    if (kind === 'triggers') {
      if (typeof item.should_trigger !== 'boolean') {
        throw new TypeError(`Case ${id} needs a boolean should_trigger`)
      }
    } else {
      if (
        typeof item.expected_output !== 'string' ||
        !item.expected_output.trim()
      ) {
        throw new Error(`Case ${id} needs expected_output`)
      }
      if (
        !Array.isArray(item.expectations) ||
        item.expectations.length === 0 ||
        item.expectations.some(
          value => typeof value !== 'string' || !value.trim(),
        )
      ) {
        throw new Error(`Case ${id} needs nonempty expectations`)
      }
      if (!Array.isArray(item.files)) {
        throw new TypeError(`Case ${id} needs a files array`)
      }
    }
  }
  await Promise.all(
    cases.flatMap(item =>
      (item.files ?? []).map(file => fixturePath(path.dirname(filename), file)),
    ),
  )
  return cases
}

export async function fixturePath(base, filename) {
  if (
    typeof filename !== 'string' ||
    !filename ||
    path.isAbsolute(filename) ||
    filename.split(/[/\\]/u).includes('..')
  ) {
    throw new Error(
      'Fixture paths must be relative and stay inside the fixture directory',
    )
  }
  /**
   * Limit writers to inputs/ so they cannot read the suite answers.
   */
  if (!filename.startsWith('inputs/')) {
    throw new Error(`Fixture files must be inside inputs/: ${filename}`)
  }
  let root = await realpath(base)
  let file = await realpath(path.resolve(root, filename))
  let relative = path.relative(path.join(root, 'inputs'), file)
  if (relative.startsWith('..') || path.isAbsolute(relative)) {
    throw new Error(`Fixture points outside its directory: ${filename}`)
  }
  if (!(await stat(file)).isFile()) {
    throw new Error(`A fixture must be a file: ${filename}`)
  }
  return file
}

export function selectCases(cases, selector, split = 'dev') {
  let selected = cases.filter(item => (item.split ?? 'dev') === split)
  if (selector) {
    let requested = selector.split(',')
    for (let key of requested) {
      if (
        selected.every(item => String(item.id) !== key && item.name !== key)
      ) {
        throw new Error(`Unknown case in ${split}: ${key}`)
      }
    }
    selected = selected.filter(
      item =>
        requested.includes(String(item.id)) || requested.includes(item.name),
    )
  }
  if (selected.length === 0) {
    throw new Error('No cases selected')
  }
  return selected
}
