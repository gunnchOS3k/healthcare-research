const {chromium}=require('playwright'),path=require('path'),fs=require('fs'),assert=require('assert'),{pathToFileURL,fileURLToPath}=require('url')
;(async()=>{
 const app=await chromium.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless:true})
 try{
 const page=await app.newPage({acceptDownloads:true})
 let errors=[];page.on('pageerror',e=>errors.push(e.message));page.on('request',r=>{if(!r.url().startsWith('file:'))errors.push(r.url())})
 await page.goto(pathToFileURL(path.join(__dirname,'index.html')).href)
 for(let width of [1366,390,320]){
  await page.setViewportSize({width,height:920})
  await page.evaluate(()=>{get('controls').reset()})
  await page.waitForFunction(()=>get('point').textContent.includes('925/501'),null,{timeout:2000})
  let out=await page.evaluate(width=>{
    let checked=0
    if(!get('verdict').textContent.includes('113.33 more'))throw Error('initial timing')
    for(let g of get('group').options)for(let b of get('block').options)for(let w of get('w').options){
     get('group').value=g.value;get('block').value=b.value;get('w').value=w.value
     render()
     let rows=db.grid.filter(r=>r.group==g.value&&r.block==b.value)
     let bars=[...document.querySelectorAll('.chartrow b')]
     if(bars.length!==4||get('future').children.length!==3||get('policies').children.length!==3)throw Error('counts')
     for(let [i,row] of rows.entries()){
       let value=(row.excess84+Number(w.value)*row.deficit84)/row.n/84
       if(Math.abs(Number(bars[i].textContent)-value)>0.000501)throw Error('score')
     }
     if(document.documentElement.scrollWidth>width+1)throw Error('width '+[g.value,b.value,w.value])
     checked++
    }
    for(let x of methods)for(let y of methods){
      get('a').value=x;get('b').value=y;render()
      if(!get('point').textContent||/NaN|undefined|Infinity/.test(get('point').textContent))throw Error('tie')
    }
    return [checked,[...document.links].map(a=>a.href)]
  },width)
  for(let p of out[1])assert(fs.existsSync(fileURLToPath(p)))
  assert.equal(out[0],175)
  console.log(width,out[0],'score views and 16 pair selections')
 }
 await page.click('button[type=reset]')
 await page.waitForFunction(()=>get('point').textContent.includes('925/501'))
 await page.selectOption('#w','1')
 assert((await page.locator('#lead').textContent()).includes('Three matches'))
 for(let item of await page.locator('[download]').all()){
  let [d]=await Promise.all([page.waitForEvent('download'),item.click()])
  assert(fs.readFileSync(await d.path()).equals(fs.readFileSync(path.join(__dirname,d.suggestedFilename()))))
 }
 assert.deepStrictEqual(errors,[]);console.log('Reset and 3 downloads verified. No errors or external requests.')
 }finally{await app.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
