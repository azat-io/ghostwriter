import { readFile, readdir, lstat } from 'node:fs/promises'
import { createHash } from 'node:crypto'
import path from 'node:path'

export async function fingerprint(directory) {
  if ((await lstat(directory)).isSymbolicLink()) {
    throw new Error(`Skill snapshot root must not be a symlink: ${directory}`)
  }
  let hash = createHash('sha256')
  async function visit(folder) {
    let entries = await readdir(folder, { withFileTypes: true })
    /**
     * Compare code points so the hash doesn't depend on the locale.
     */
    entries.sort(
      (left, right) =>
        Number(left.name > right.name) - Number(left.name < right.name),
    )
    let records = await Promise.all(
      entries.map(async entry => {
        let filename = path.join(folder, entry.name)
        if (entry.isSymbolicLink()) {
          throw new Error(
            `Skill snapshots must not contain symlinks: ${filename}`,
          )
        }
        if (entry.isDirectory()) {
          return visit(filename)
        }
        if (entry.isFile()) {
          return [{ content: await readFile(filename), filename }]
        }
        return []
      }),
    )
    return records.flat()
  }
  let records = await visit(directory)
  for (let record of records) {
    hash.update(
      path.relative(directory, record.filename).split(path.sep).join('/'),
    )
    hash.update('\0')
    hash.update(record.content)
    hash.update('\0')
  }
  return hash.digest('hex')
}
