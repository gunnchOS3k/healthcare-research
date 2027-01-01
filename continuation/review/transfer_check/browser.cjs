const {chromium}=require('playwright'),fs=require('node:fs'),path=require('node:path')
const assert=require('node:assert/strict'),{fileURLToPath,pathToFileURL}=require('node:url')
;(async()=>{
 const b=await chromium.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless:true})
 try{
 const p=await b.newPage({acceptDownloads:true,serviceWorkers:'block'})
 const errs=[];p.on('pageerror',e=>errs.push(e.message))
 await p.route('**/*',a=>{if(a.request().url().startsWith('file:'))return a.continue();errs.push('remote');return a.abort()})
 for(const width of [1366,390,320]){
   await p.setViewportSize({width,height:900})
   await p.goto(pathToFileURL(path.join(__dirname,'index.html')).href)
   const by=id=>p.locator('#'+id)
   assert.equal(await by('project').inputValue(),'PE-04')
   if(process.env.CHECK_DIR)await p.screenshot({path:path.join(process.env.CHECK_DIR,'lesson-'+width+'.png'),fullPage:true})
   await p.locator('[data-value=up]').focus();await p.keyboard.press('Space');await p.keyboard.press('Tab')
   await by('reveal').click();assert.match(await by('feedback').innerText(),/Correct/)
   await by('pick').selectOption('1');assert(await by('answer').isHidden())
   await by('reveal').click();assert.match(await by('feedback').innerText(),/Review/)
   await by('next').click();assert(await by('answer').isHidden())
   for(const [name,n] of Object.entries({opposite:11,ties:46,labels:5,one:5,statuses:1,unpaired:3,all:120})){
    await by('filter').selectOption(name);assert.equal(await p.locator('#project option').count(),n)
   }
   await by('search').fill('zzz');assert(await by('content').isHidden())
   await by('search').fill('HC-02');assert.equal(await by('project').inputValue(),'HC-02')
   await by('reset').click()
   const tested=await p.evaluate(()=>{
    const rows=JSON.parse(document.getElementById('data').textContent)
    const check=(x,label)=>{if(!x)throw Error(label)}
    const files=new Set()
    let total=0
    const get=x=>document.getElementById(x)
    for(const r of rows){
     get('project').value=r.id;get('project').dispatchEvent(new Event('change'))
     check(get('heading').innerText.startsWith(r.id),r.id)
     files.add(get('lesson').href);files.add(get('source').href)
     check(get('example').innerText.includes(r.lesson.direction.includes('→')?r.lesson.direction:r.lesson.delta),'worked '+r.id)
     check(get('only').hidden===!!r.more.length,'single '+r.id)
     check(document.documentElement.scrollWidth<=innerWidth,'overflow '+r.id)
     total++
     for(const [i,a] of r.more.entries()){
      get('pick').value=String(i);get('pick').dispatchEvent(new Event('change'))
      check(get('answer').hidden&&!get('answer').textContent&&get('interpret').hidden,'reset')
      check(!get('unknown').querySelector('b'),'revealed')
      const right=r.lesson_delta===''?a.comparison:a.direction
      const choices=[...get('choices').querySelectorAll('button')]
      choices.find(x=>x.dataset.value===right).click();get('reveal').click()
      check(get('feedback').innerText.startsWith('Correct')&&!get('answer').hidden,'feedback '+r.id)
      for(const side of ['first','second'])check(get('answer').innerText.includes(a[side+'_status']||a[side+'_value']),'value '+r.id)
      if(a.delta)check(get('answer').innerText.includes('= '+a.delta),'answer '+r.id)
      if(a.direction==='status')check(!get('answer').innerText.includes('= 0'),'sentinel')
      check(document.documentElement.scrollWidth<=innerWidth,'overflow open '+r.id)
      total++
     }
    }
    return {total,files:[...files]}
   })
   assert.equal(tested.files.length,240)
   tested.files.forEach(f=>assert(fs.existsSync(fileURLToPath(f))))
   assert.equal(tested.total,1529)
   await by('reset').click()
   await p.locator('[data-value=down]').click();await by('reveal').click()
   assert.match(await by('feedback').innerText(),/Check/)
   await p.emulateMedia({media:'print'})
   assert(await by('print').isHidden());assert(await by('answer').isVisible())
   await p.emulateMedia({media:'screen'})
   const downloading=p.waitForEvent('download')
   await p.locator('a[download]').click()
   const file=await downloading
   assert(fs.readFileSync(await file.path()).equals(fs.readFileSync(path.join(__dirname,'pairs.csv'))))
   console.log(width,tested.total,'examples, 240 sources, filters, feedback, keyboard, all widths, print media and export')
 }
 assert.deepEqual(errs,[])
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
