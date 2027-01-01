const {chromium}=require('playwright'),path=require('path'),assert=require('assert'),{pathToFileURL}=require('url')
const {execFileSync}=require('child_process')
;(async()=>{
 const folder=path.resolve(__dirname,'../review/launch_support/results')
 const records=JSON.parse(execFileSync('python3',['-B','-c',`import csv,json,pathlib
print(json.dumps({p.stem:list(csv.DictReader(p.open())) for p in pathlib.Path('.').glob('*.csv') if p.stem not in ('controls','profiles')}))`],{cwd:folder,maxBuffer:5000000}))
 const app=await chromium.launch({executablePath:process.env.CHROME_PATH||'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless:true})
 try{for(const width of [1366,390]){
   const page=await app.newPage({viewport:{width,height:900}})
   const errors=[]
   page.on('pageerror',e=>errors.push(e.message))
   page.on('request',r=>{if(/^http/.test(r.url()))errors.push('remote request')})
   await page.goto(pathToFileURL(path.join(folder,'dashboard.html')).href)
   const count=await page.evaluate(records=>{
    let n=0
    for(const [key,spec] of Object.entries(configs)){
      document.getElementById(key).click()
      const keys=spec.keys.split(' ')
      const raw=(r,k)=>k==='floors'?r.training_floor+' / '+r.quality_floor:r[k]
      function check(e,x){if(e.textContent!==x&&(!(x&&e.textContent)||Number(e.textContent)!==Number(x)))throw Error(key+' '+e.textContent+' vs '+x)}
      for(const row of records[key]){
        for(const field of keys){
          const el=document.getElementById('control-'+field)
          el.value=raw(row,field);el.dispatchEvent(new Event('change'))
        }
        if(document.documentElement.scrollWidth>innerWidth+1)throw Error(key+' wide')
        Object.keys(spec.cards).forEach((k,j)=>check(document.querySelectorAll('#cards strong')[j],row[k]))
        for(const [index,[name,title,fields]] of spec.details.entries()){
          const src=records[name].filter(r=>keys.every(k=>raw(r,k)===raw(row,k)))
          const table=document.querySelectorAll('#tables table')[index].tBodies[0].rows
          if(!table.length||table.length!==src.length)throw Error(name+' count '+table.length+' '+src.length)
          src.forEach((item,j)=>fields.split(' ').forEach((col,i)=>check(table[j].children[i],item[col])))
        }
        n++
      }
    }
    return n
   },records)
   assert.equal(count,124);assert.deepEqual(errors,[])
   console.log(width,count,'launch summaries and traces matched')
   await page.goto(pathToFileURL(path.join(folder,'../../oversight_limits/results/cases.html')).href)
   const reveal=await page.evaluate(()=>{
      const articles=[...document.querySelectorAll('article')]
      let details=0
      for(const a of articles){
        const q=[...a.querySelectorAll('details')]
        if(q.length===0)throw Error('missing reveals')
        for(const d of q){
          if(d.open)throw Error('premature reveal')
          d.querySelector('summary').click()
          if(!d.open||document.documentElement.scrollWidth>innerWidth+1)throw Error(a.id+' failed reveal or overflow')
          details++
          d.querySelector('summary').click()
        }
      }
      return [articles.length,details]
   })
   assert.equal(reveal[0],12);console.log(width,reveal,'cases and reveals')
   assert.deepEqual(errors,[]);await page.close()
 }}finally{await app.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
