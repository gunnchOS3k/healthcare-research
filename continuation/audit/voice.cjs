const {chromium}=require('playwright'),path=require('path'),assert=require('assert'),{pathToFileURL}=require('url')
const {execFileSync}=require('child_process')
;(async()=>{
 const folder=path.resolve(__dirname,'../review/voice_response/results')
 const records=JSON.parse(execFileSync('python3',['-B','-c',`import csv,json,pathlib
print(json.dumps({p.stem:list(csv.DictReader(p.open())) for p in pathlib.Path('.').glob('*.csv')}))`],{cwd:folder,maxBuffer:6000000}))
 const app=await chromium.launch({executablePath:process.env.CHROME_PATH||'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless:true})
 try{
 for(const width of [1366,390]){
   const page=await app.newPage({viewport:{width,height:900}})
   const errors=[]
   page.on('pageerror',e=>errors.push(e.message))
   page.on('request',r=>{if(/^http/.test(r.url()))errors.push('remote request')})
   await page.goto(pathToFileURL(path.join(folder,'dashboard.html')).href)
   const count=await page.evaluate(records=>{
    let n=0
    for(const [study,spec] of Object.entries(config)){
      document.getElementById(study).click()
      for(const row of records[study]){
        for(const field of spec.keys){
          const el=document.getElementById('control-'+field)
          el.value=row[field];el.dispatchEvent(new Event('change'))
        }
        if(document.documentElement.scrollWidth>innerWidth+1)throw Error(study+' wide')
        function check(el,raw){
          const want=raw===''?'—':/^-?\d+\.\d+$/.test(raw)?(+raw).toFixed(3):raw
          if(el.textContent!==want)throw Error(study+' text '+el.textContent+' vs '+want)
        }
        spec.cards.forEach(([field],j)=>check(document.querySelectorAll('#cards strong')[j],row[field]))
        const src=records[spec.detail].filter(r=>spec.keys.every(k=>!(k in r)||r[k]===row[k]))
        const table=document.querySelectorAll('#ledger tbody tr')
        if(!table.length||table.length!==src.length)throw Error(study+' ledger')
        src.forEach((item,j)=>spec.columns.forEach((col,i)=>check(table[j].children[i],item[col])))
        n++
      }
    }
    return n
   },records)
   assert.equal(count,228);assert.deepEqual(errors,[])
   console.log(width,count,'cards and detail tables matched')
   await page.close()
 }
 }finally{await app.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
