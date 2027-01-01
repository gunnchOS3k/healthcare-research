const {chromium}=require('playwright')
const path=require('path'),{pathToFileURL}=require('url'),assert=require('assert')
;(async()=>{
  const app=await chromium.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless:true})
  try {
    const page=await app.newPage(),errors=[]
    await page.route('**/*',async r=> {
      if(!r.request().url().startsWith('file:')){errors.push(r.request().url()); return r.abort()}
      return r.continue()
    })
    page.on('pageerror',e=>errors.push(e.message))
    for(const id of ['AI-02','HE-01','HF-05','SC-02','SC-05']){
      await page.goto(pathToFileURL(path.join(__dirname,id+'.html')).href)
      assert.strictEqual(await page.locator('h2').count(),3)
      assert.strictEqual(await page.locator('th[scope=col]').count(),4)
      for(const width of [320,390,1366]){
        await page.setViewportSize({width,height:900})
        assert(await page.evaluate(()=>document.documentElement.scrollWidth<=window.innerWidth),id+' overflow '+width)
      }
      for(const format of ['Letter','A4']){
        const pdf=await page.pdf({format,displayHeaderFooter:false,printBackground:true})
        const count=(pdf.toString('latin1').match(/\/Type\s*\/Page\b/g)||[]).length
        assert.strictEqual(count,1,id+' '+format+' page count '+count)
      }
      console.log(id,'fits at 320/390/1366 and prints to one page at Letter and A4')
    }
    assert.deepStrictEqual(errors,[])
    console.log('No page errors or external requests')
  } finally { await app.close() }
})().catch(e=>{console.error(e);process.exitCode=1})
