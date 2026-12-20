const {getEncoding}=require('js-tiktoken')
const fs=require('node:fs'), path=require('node:path')
let enc=getEncoding('o200k_base')
let dir=process.argv[2]||'skills/ghostwriter'
let core=new Set('goal filler verbs syntax complex-sentences idea-load redundancy abstractions facts paragraphs'.split(' '))
let sizes=['SKILL.md',...fs.readdirSync(path.join(dir,'rules')).filter(f=>f.endsWith('.md')).sort().map(f=>'rules/'+f)].map(file=>{
 let s=fs.readFileSync(path.join(dir,file),'utf8')
 return {file,mandatory:file==='SKILL.md'||core.has(path.basename(file,'.md')),bytes:Buffer.byteLength(s),words:s.trim().split(/\s+/).length,tokens:enc.encode(s).length}
})
console.log(JSON.stringify(sizes,null,2))
