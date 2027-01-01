const {chromium}=require('playwright'), path=require('path'),fs=require('fs'),assert=require('assert'),{pathToFileURL}=require('url')
;(async()=>{
 const root=path.resolve(__dirname,'../review/scheduling')
 const [head,...lines]=fs.readFileSync(path.join(root,'results/comparisons.csv'),'utf8').trim().split(/\r?\n/).map(l=>l.split(','))
 assert(lines.length===432 && lines.every(r=>r.length===head.length))
 const groups=new Map()
 for(const row of lines){
   if(row.at(-1)!=='1')continue
   let k=row.slice(0,5).join('/')
   if(!groups.has(k))groups.set(k,[])
   groups.get(k).push(Object.fromEntries(head.map((v,i)=>[v,row[i]])))
 }
 assert.equal(groups.size,144)
 const app=await chromium.launch({executablePath:process.env.CHROME_PATH||'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless:true})
 try{
 for(let width of [1366,390]){
   const page=await app.newPage({viewport:{width,height:900},acceptDownloads:true})
   const errors=[]
   page.on('pageerror',e=>errors.push(e.message))
   page.on('request',r=>{if(/^http/.test(r.url()))errors.push('remote request')})
   await page.goto(pathToFileURL(path.join(root,'chart.html')).href)
   const before=await page.locator('#out').innerText()
   const problems=await page.evaluate(sets=>{
    let fails=[]
    let check=(ok,s)=>{if(!ok)fails.push(s)}
    const cash=new Intl.NumberFormat('en-US',{style:'currency',currency:'USD'})
    const controls=[...document.querySelectorAll('select')]
    const select=()=>controls[4].dispatchEvent(new Event('change',{bubbles:true}))
    for(const [key,group] of sets){
      key.split('/').forEach((v,i)=>controls[i].value=v);select()
      const found=[...document.querySelectorAll('.result')]
      check(found.length===3,key+' cardinality')
      for(const row of group){
        const block=found.find(v=>v.dataset.rule===row.window)
        const money=[...new Set([row.lowest_usd,row.highest_usd])].map(v=>cash.format(Number(v))).join(' to ')
        check(block?.querySelector('.num').textContent===money,key+' '+row.window+' money')
        check(block?.querySelector('.count').textContent.includes(' '+row.positive_calendars+' of 495 positive'),key+' count')
        const track=block.querySelector('.band')
        const bounds=[row.any_threshold,row.every_threshold].map(t=>t==='unreachable'?1:+t)
        const pos=s=>parseFloat(track.querySelector(s).style.left)/100
        check(Math.abs(pos('.partial')-bounds[0])<1e-5&&Math.abs(pos('.certain')-bounds[1])<1e-5&&Math.abs(pos('b')-Number(row.conversion))<1e-5,key+' scale')
      }
      check(document.documentElement.scrollWidth<=innerWidth+1,key+' overflow')
    }
    controls[0].selectedIndex=-1;select()
    check(!document.querySelector('.result')&&document.querySelector('#summary').textContent.includes('No estimate'),'stale')
    return fails
   },[...groups])
   assert.deepEqual(problems.slice(0,6),[])
   await page.locator('#reset').click()
   assert.equal(await page.locator('#out').innerText(),before)
   for(const name of ['comparisons','thresholds']){
     const [download]=await Promise.all([page.waitForEvent('download',{timeout:5000}),page.locator('a[href="results/'+name+'.csv"]').click()])
     assert(fs.readFileSync(await download.path()).equals(fs.readFileSync(path.join(root,'results',name+'.csv'))))
   }
   assert.deepEqual(errors,[])
   console.log(width,groups.size,'choices, 432 ranges, 2 byte checks, invalid and reset OK')
   await page.close()
 }
 }finally{await app.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
