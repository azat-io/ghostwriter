// Executed by check.py with the repository as cwd. No package installation.
import { readFileSync } from 'node:fs'
import { decodeHTMLStrict } from 'entities'
import GithubSlugger from 'github-slugger'
import { marked } from 'marked'

function rendered(tokens) {
  return tokens.map(t => {
    if (t.tokens) return rendered(t.tokens)
    if (['html', 'br'].includes(t.type)) return ''
    return ['codespan', 'escape'].includes(t.type) ? t.text : decodeHTMLStrict(t.text || '')
  }).join('')
}

function inspect(text) {
  const anchors = [], links = [], titles = [], rows = []
  const slugs = new GithubSlugger()
  const body = text.replace(/^---\r?\n[\s\S]*?\r?\n---\r?\n/u, '')
  marked.walkTokens(marked.lexer(body), t => {
    if (t.type === 'heading') {
      const title = rendered(t.tokens)
      anchors.push(slugs.slug(title))
      if (t.depth === 1) titles.push(title)
    }
    if (['image', 'link'].includes(t.type)) links.push([t.href, t.tokens ? rendered(t.tokens) : t.text])
    if (t.type === 'table') for (const row of t.rows) rows.push(row.map(c => c.text))
    if (t.type === 'html') {
      const raw = t.raw.replace(/<!--[\s\S]*?-->/gu, '')
      for (const m of raw.matchAll(/<[^>]*?\s(id|name|href|src)\s*=\s*(["'])(.*?)\2/giu)) {
        if (['href', 'src'].includes(m[1].toLowerCase())) links.push([m[3], ''])
        else anchors.push(m[3])
      }
    }
  })
  return { anchors, links, titles, rows }
}

const docs = JSON.parse(readFileSync(0, 'utf8'))
console.log(JSON.stringify(docs.map(inspect)))
