// Recreate graph, registry, bilingual field notes and English test cases.
// Run at the project root with dependencies already installed.
import { strict as assert } from 'node:assert'
import { execFileSync } from 'node:child_process'
import { readFileSync, mkdirSync, writeFileSync } from 'node:fs'
import { createRequire } from 'node:module'
import { posix, resolve, join } from 'node:path'
const requireHere = createRequire(resolve('package.json'))
const { default: GithubSlugger } = await import(requireHere.resolve('github-slugger'))
const { marked } = await import(requireHere.resolve('marked'))
const base = 'bacf48d03172cccbb02e3705b5eea85137d987a6'
const prefix = 'skills/ghostwriter/'
const origin = 'https://github.com/azat-io/ghostwriter/blob/' + base + '/'
function git(...args) {
  return execFileSync('git', args, { encoding: 'utf8' })
}
const destination = process.argv[2]
if (!destination) throw Error('Choose an output directory for the regenerated files')
mkdirSync(destination, {recursive:true})
function output(name, data) {
  writeFileSync(join(destination, name + '.json'), JSON.stringify(data, null, 2) + '\n')
}
const files = git('ls-tree','--name-only','-r',base,'--',prefix)
  .trim().split('\n').map(f => f.slice(prefix.length))
const edges = []
const nodes = []
const counts = {}
const documents = {}
const kind = (file, line, to) => {
  if (file !== 'SKILL.md') return 'reference'
  if (line>=33 && line<=38) return 'core'
  if (line>=56 && line<=63) return 'genre'
  if (line>=416 && line<464) return 'check'
  if ([95,110].includes(line) || (line>=150 && line<288)) return 'signal'
  if (line>=138 && line<416 && to.startsWith('rules/')) return 'pass'
  return 'reference'
}
for (const file of files) {
  const source = git('show', base + ':' + prefix + file)
  const body = source.replace(/^---\n[\s\S]*?\n---\n/, m => m.replace(/[^\n]/g,' '))
  const tokens = marked.lexer(body)
  const slugger = new GithubSlugger()
  documents[file] = body.split('\n')
  counts[file] = source.trim().split(/\s+/u).length
  let section = null
  let headOffset = 0, linkOffset = 0
  function locate(raw, offset) {
    const start = body.indexOf(raw, offset)
    assert(start>=0, file+' / '+raw)
    return [body.slice(0,start).split('\n').length,start+raw.length]
  }
  marked.walkTokens(tokens, token => {
    if (token.type==='heading') {
      const [line, offset] = locate(token.raw,headOffset)
      headOffset = offset
      section = file + '#' + slugger.slug(token.text)
      nodes.push({section, line, depth:token.depth, title:token.text})
    } else if (token.type==='link') {
      const [line, offset] = locate(token.raw,linkOffset)
      linkOffset = offset
      if (/^[a-z]+:/i.test(token.href)) return
      const [relative, fragment] = token.href.split('#')
      const target = relative ? posix.join(posix.dirname(file),relative) : file
      const to = target + (fragment ? '#' + fragment : '')
      edges.push({from:section,line,to,kind:kind(file,line,to)})
    }
  })
}
const nodeByKey = Object.fromEntries(nodes.map(row => [row.section,row]))
const sortedKinds = {}
for (const edge of edges) {
  assert(nodeByKey[edge.from].line<=edge.line)
  assert(nodeByKey[edge.to] || files.includes(edge.to),edge.to)
  sortedKinds[edge.kind]=(sortedKinds[edge.kind]??0)+1
  if (!edge.to.includes('#')) edge.to = nodes.find(n => n.section.startsWith(edge.to+'#')).section
}
const core = edges.filter(e=>e.kind==='core').map(e=>e.to.split('#')[0])
assert.equal(core.length,10)
const basicWords = ['SKILL.md',...core].reduce((s,k)=>s+counts[k],0)
const links = files.map(file => [file,[...new Set(edges.filter(e=>e.from.startsWith(file+'#')).map(e=>e.to.split('#')[0]))]])
const direct = links.find(([key])=>key==='SKILL.md')[1].filter(k=>k!=='SKILL.md').length
function reach(key) {
  const visited = new Set(), queue = [key]
  while (queue.length) {
    const node = queue.pop()
    if (visited.has(node)) continue
    visited.add(node)
    queue.push(...links.find(([key])=>key===node)[1])
  }
  return visited.size
}
const reachSizes = files.map(reach)
const examples = {
  'short-mail': ['Edit a note to Maya: “Please review issue 18 today. Thanks for reporting it.”', ['introductory-words']],
  'readme': ['Edit the intro of a draft README: “# Wick\nWick reads CSV.”', ['structure','headings','promotion']],
  'incident': ['Edit the two-sentence incident update: “Checkout failed at 06:00 UTC. We restored checkout at 06:08 UTC.”', ['euphemisms','officialese']],
  'guide': ['Edit a multi-section guide that teaches first-time users to import CSV, with a title and a troubleshooting section.', ['structure','headings','explaining']],
}
const routes = Object.fromEntries(Object.entries(examples).map(([id,[prompt,extra]])=>{
  const files=['SKILL.md',...core,...extra.map(s=>'rules/'+s+'.md')]
  return [id,{prompt,files,words:files.reduce((s,file)=>s+counts[file],0)}]
}))
const metrics = {files:files.length, sections:nodes.length, edges:edges.length, sortedKinds,
  direct, basicWords, minReach:Math.min(...reachSizes), maxReach:Math.max(...reachSizes)}
output('graph',{base, origin:origin+prefix,metrics,counts,core,routes,nodes,edges})
const [fields,...lines] = readFileSync(new URL('catalog.psv',import.meta.url),'utf8').trim().split('\n')
const header = fields.split('|')
const evals=[]
function add(name,prompt,key,tags=['rule-probe']) {
  const item={id:7100+evals.length,name,split:'dev',tags,prompt:prompt.replaceAll('\\n','\n'),files:[],expected_output:key,expectations:[key]}
  evals.push(item)
  return name
}
const observationKeys = {
  'facts':['arithmetic.json','mutations.json'],
  'abstruse-wording':['arithmetic.json'],
  'filler':['npm-example.json','git-examples.json'],
  'introductory-words':['git-examples.json','arithmetic.json'],
  'paragraphs':['git-examples.json'],
  'verbs':['arithmetic.json'],
  'requests-to-soften':['arithmetic.json'],
  'vague-words':['arithmetic.json','mutations.json'],
  'headings':['anchors.json','mutations.json'],
  'evaluations':['arithmetic.json'],
}
const registry = lines.map(line=>{
  const parts=line.split('|')
  assert.equal(parts.length,header.length)
  const row=Object.fromEntries(header.map((field,index)=>[field,parts[index]]))
  const file='rules/'+row.rule+'.md'
  function ref(file,line) {
    assert(documents[file][Number(line)-1]?.trim(),file+' at '+line)
    return origin+prefix+file+'#L'+line
  }
  const links=edges.filter(e=>e.from.startsWith('SKILL.md#') && e.to.startsWith(file+'#'))
  assert(links.length)
  const probes = ['change','protect'].map(op=>add('rule-'+row.rule+'-'+op,row[op],row[op+'Key']))
  return {rule:row.rule,path:prefix+file,passes:row.passes.split(' '),trigger:row.trigger,action:row.action,keep:row.keep,
    home:ref(file,row.focus), exception:ref(file,row.exception),summary:ref('SKILL.md',row.summary),
    entry:links.map(e=>[e.line,e.kind]), discoverabilityNote:row.discoverability==='-'?null:row.discoverability,
    probes, relatedDev:Number(row.dev),observation:observationKeys[row.rule]??['static-only']}
})
assert.equal(new Set(registry.map(row=>row.path)).size, files.length-1)
output('registry',registry)

const common='Scope: an unpublished guide for operators. All facts are in the text below.\n\n# Upgrade to 3\n\n## Background\nIt is worth noting that version 3 reads TOML.\n\n## Before you upgrade\nBack up data/ first. Version 3 converts it. Version 2 cannot read the converted files.'
for (const [mode,request,key] of [
  ['point','Remove only the filler in the first sentence.','Drop the introductory aside only. Leave both headings, structure and all other wording unchanged.'],
  ['edit','Polish the guide.','Drop the aside, keep both sections in order, the TOML fact, the prior backup, conversion and the version 2 limit.'],
  ['restructure','Restructure this around what an operator needs to do.','Make the prior backup prominent before upgrade steps. Keep TOML, conversion and the version 2 limit. Do not invent a command.'],
  ['draft','Draft a short release announcement for the operations channel from this guide.','Write a new standalone announcement with the backup before migration, TOML, conversion and the version 2 limit. No unsupported date or command.'],
  ['review','Review the guide. Do not rewrite it.','Identify the aside and the buried precondition by quote or location. Suggest fixes without delivering a complete rewrite.'],
]) add('mode-'+mode, request+'\n'+common,key,['mode',mode])
add('rule-headings-swap','Review this proposed reorder for a published GitHub page. Current order: Linux, then Windows. Both sections have the exact heading “## Setup”. We link readers to Windows at #setup-1. Proposal: move Windows above Linux. What happens to the link?', 'The link still resolves but points to Linux. The new Windows target is #setup. Do not claim to have checked external links.')
add('rule-headings-rename','Review a proposed change for a published GitHub page. Two consecutive “## Setup” headings cover Linux and Windows, respectively. A Windows link points to #setup-1. We propose changing the first heading to “## Install Linux”.', 'The untouched Windows section becomes #setup. #setup-1 breaks. Do not say that the untouched section is unaffected.')
output('probes',{skill_name:'ghostwriter',evals})
console.log({...metrics, probes:evals.length})
const examplesByLocation = {}
for (const line of readFileSync(new URL('example-notes.psv', import.meta.url),'utf8').trim().split('\n')) {
  const [rule,...notes] = line.split('|')
  for (const note of notes) {
    const [number,category,...words]=note.split(' ')
    const location = 'rules/'+rule+'.md:'+number
    assert(!examplesByLocation[location])
    examplesByLocation[location]={category,point:words.join(' ')}
  }
}
const records = []
for (const file of files.filter(p=>p.startsWith('rules/'))) {
  const text=documents[file].join('\n')
  for (const m of text.matchAll(/^- .*(?:\n  .*)*/gm)) {
    if (!m[0].includes('→')) continue
    const line=text.slice(0,m.index).split('\n').length
    const key=file+':'+line
    assert(examplesByLocation[key], key)
    records.push({location:key,...examplesByLocation[key],source:origin+prefix+file+'#L'+line})
  }
}
assert.equal(records.length,Object.keys(examplesByLocation).length)
output('examples', records)
console.log(Object.fromEntries([...new Set(records.map(row=>row.category))].map(k=>[k,records.filter(r=>r.category===k).length])))
