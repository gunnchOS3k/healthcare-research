const {chromium}=require('playwright'),fs=require('fs'),path=require('path'),assert=require('assert'),{pathToFileURL}=require('url')
const folder=path.resolve(__dirname,'../center/closeout')
function csv(name){
 const [names,...lines]=fs.readFileSync(path.join(folder,'results/'+name+'.csv'),'utf8').trim().split(/\r?\n/).map(r=>r.split(','))
 return lines.map(r=>{assert.equal(r.length,names.length);return Object.fromEntries(names.map((k,i)=>[k,r[i]]))})
}
;(async()=>{
 const sets={}
 for(const r of csv('options'))(sets[r.case]??={rows:[],choices:{}}).rows.push(r)
 for(const r of csv('choices'))sets[r.case].choices[r.hours]=r.policy
 assert.equal(Object.keys(sets).length,592)
 const app=await chromium.launch({executablePath:process.env.CHROME_PATH||'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless:true})
 try{for(const width of [1366,390,360]){
    const p=await app.newPage({viewport:{width,height:900},acceptDownloads:true})
    const errors=[];p.on('pageerror',e=>errors.push(e.message));p.on('request',r=>{if(/^http/.test(r.url()))errors.push('remote')})
    await p.goto(pathToFileURL(path.join(folder,'finish.html')).href)
    let count=await p.evaluate(({sets,width})=>{
     const input=[...document.querySelectorAll('select')],change=i=>input[i].dispatchEvent(new Event('change'))
     const money=x=>'$'+Number(x).toLocaleString('en-US')
     const initial=document.getElementById('cases').innerText
     let count=0
     for(const [id,item] of Object.entries(sets)){
       if(width===360&&count>=18)break
       id.split('-').forEach((v,i)=>{input[i].value=v;if(i===2)change(2)})
       for(const d of ['72','96','all'])for(const l of ['0','30']){
         input[6].value=d;input[7].value=l;change(7)
         const winner=document.querySelector('article.best')?.dataset.policy||'none'
         if(winner!==item.choices[d])throw Error(id+' winner '+winner)
         for(const r of item.rows){
           const card=document.querySelector('article[data-policy="'+r.policy+'"]')
           if(card.querySelector('.num').textContent!==money(r.total_cost))throw Error(id+' cost')
           let fields=[money(r.extra_cost),r.extra_days,'Hour '+r.last_min/60,''+r.extra_office_min/60,''+r.extra_clean_min/60,money(r['advance'+l]),money(r.settled)]
           if([...card.querySelectorAll('dd')].some((e,i)=>e.textContent!==fields[i]))throw Error(id+' fields')
         }
         count++
       }
       if(document.documentElement.scrollWidth>innerWidth+1)throw Error(id+' overflow')
     }
     input[4].selectedIndex=-1;change(4);if(document.querySelector('article'))throw Error('stale results')
     document.querySelector('#reset').click()
     if(document.getElementById('cases').innerText!==initial)throw Error('reset')
     return count
    },{sets,width})
    for(const name of ['options','daily','events']){
      const [download]=await Promise.all([p.waitForEvent('download',{timeout:7000}),p.locator('a[download][href="results/'+name+'.csv"]').click()])
      assert(fs.readFileSync(await download.path()).equals(fs.readFileSync(path.join(folder,'results',name+'.csv'))))
    }
    console.log(width,count,'settings, three files, no errors',errors);assert.deepEqual(errors,[]);await p.close()
 }}finally{await app.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
