const {chromium}=require('playwright'),path=require('path'),fs=require('fs'),assert=require('assert'),{pathToFileURL,fileURLToPath}=require('url')
;(async()=>{
 const root=path.resolve(__dirname,'../review/decisions')
 const app=await chromium.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless:true})
 try{
 const page=await app.newPage({acceptDownloads:true})
 let errs=[];page.on('pageerror',e=>errs.push(e.message));page.on('request',r=>{if(!r.url().startsWith('file:'))errs.push('unexpected '+r.url())})
 await page.goto(pathToFileURL(path.join(root,'index.html')).href)
 for(let width of [1366,390,320]){
   await page.setViewportSize({width,height:870})
   let res=await page.evaluate(width=>{
    let targets=new Set(),count=0
    for(let p of notes){
      location.hash=p.candidate;render()
      assertCase()
      function assertCase(){
       let k=p.candidate
       if(document.querySelectorAll(".reuse button").length!==data.flags.filter(v=>[v.a,v.b].includes(k)).length)throw Error("content "+k)
       if(document.querySelectorAll(".followup").length!==data.checks.filter(v=>v.candidate===k).length)throw Error("further "+k)
      }
      let articles=[...document.querySelectorAll('#rows article')]
      if(!document.querySelector('#paper h2').textContent.startsWith(p.candidate)||articles.length!==p.projects.split('|').length)throw Error('candidate '+p.candidate)
      document.querySelector('details').open=true
      if(document.documentElement.scrollWidth>width+1)throw Error('width '+width+' '+p.candidate)
      for(let item of articles){
        let id=item.querySelector('h3').textContent.split(' ')[0],x=data.projects[id]
        if(!item.querySelector('.value').textContent.endsWith(x.value_a+' → '+x.value_b))throw Error(id)
        count++
      }
      for(let a of document.links)targets.add(a.href.split('#')[0])
    }
    location.hash='B02';render()
    return {count,targets:[...targets],length:notes.length}
   },width)
   assert(res.count===174&&res.length===50)
   for(let t of res.targets)assert(fs.existsSync(fileURLToPath(t)),t)
   await page.fill('#filter','HI-05');assert.equal(await page.locator('#list button').count(),4)
   await page.fill('#filter','no such study');assert.equal(await page.locator('#list button').count(),0)
   await page.click('#clear');assert.equal(await page.locator('#list button').count(),50)
   await page.locator('#list button').first().focus();await page.keyboard.press('Enter');await page.waitForURL(/#A01$/)
   for(let name of ['questions','edges','pairs','cases','reuse','matches','assets','followups']){
    let [file]=await Promise.all([page.waitForEvent('download'),page.locator('a[href="'+name+'.csv"]').click()])
    assert(fs.readFileSync(await file.path()).equals(fs.readFileSync(path.join(root,name+'.csv'))))
   }
   console.log(width,res.length,res.count,res.targets.length)
 }
 assert.deepStrictEqual(errs,[])
 } finally {await app.close()}
})()
