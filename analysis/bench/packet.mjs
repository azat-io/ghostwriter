// node packet.mjs CHECKOUT DEST SKILL_DIR_or_- SUITE.json id,id
import {resolve,dirname,join} from 'node:path'
import {readFileSync,writeFileSync,cpSync,mkdirSync} from 'node:fs'
import {pathToFileURL} from 'node:url'
let [root, dest, skill, suite, ids]=process.argv.slice(2)
let {taskPrompt}=await import(pathToFileURL(resolve(root,'scripts/lib/evaluation/grading-prompt.js')))
let data=JSON.parse(readFileSync(suite))
let cases=ids.split(',').map(id=>(data.evals||data).find(item=>String(item.id)===id))
let folder='skill/ghostwriter'
mkdirSync(dest,{recursive:false})
if(skill!=='-')cpSync(skill,join(dest,folder),{recursive:true})
let requests=cases.map((item,i)=>{
 for(let f of item.files) {
   if(!f.startsWith('inputs/')||f.includes('..')) throw Error(f)
   cpSync(join(dirname(suite),f),join(dest,f))
 }
 let msg=taskPrompt(item,skill==='-'?{}:{skill:folder})
 return '## Request '+(i+1)+'\n\n'+msg
})
writeFileSync(join(dest,'requests.md'),requests.join('\n\n'))
