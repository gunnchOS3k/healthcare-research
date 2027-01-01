const {chromium}=require('playwright'),path=require('path'),assert=require('assert'),{pathToFileURL}=require('url')
;(async()=>{
 const app=await chromium.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless:true})
 try {
  const page=await app.newPage()
  const errs=[]
  page.on('pageerror',e=>errs.push(e.message))
  page.on('request',r=>{if(!r.url().startsWith('file:'))errs.push('unexpected request '+r.url())})
  page.on('console',m=>{if(m.type()==='error')errs.push(m.text())})
  await page.goto(pathToFileURL(path.join(__dirname,'results/index.html')).href)
  const txt=async id=>page.locator('#'+id).innerText()
  for(const width of [1366,390,320]){
    await page.setViewportSize({width,height:870})
    await page.click('#reset')
    assert.strictEqual(await page.locator('.mark').count(),206)
    assert.strictEqual(await page.locator('#tract option').count(),206)
    assert((await txt('facts')).includes('177 / 4 / 1'))
    assert((await txt('status')).includes('10 of 10'))
    await page.click('#next')
    assert.strictEqual(await page.locator('#threshold').inputValue(),'41')
    assert((await txt('now')).includes('Lake 10'))
    await page.selectOption('#floor','1')
    assert((await txt('now')).includes('Porter 1'))
    await page.click('#small')
    assert((await txt('removed')).includes('3,498'))
    await page.selectOption('#rule','lower_joint')
    await page.locator('#now button').first().focus()
    await page.keyboard.press('Enter')
    assert(await page.evaluate(()=>document.activeElement.id==='focus'))
    await page.click('#zoom')
    assert((await page.locator('.mark').count())<206)
    await page.click('#home')
    assert.strictEqual(await page.locator('.mark').count(),206)
    await page.selectOption('#tract','1400000US18089990000')
    assert((await txt('warning')).includes('Zero estimated'))
    await page.fill('#threshold','')
    assert(await page.locator('#panels').isHidden())
    await page.fill('#threshold','3173')
    assert((await txt('status')).includes('No feasible list'))
    assert.strictEqual(await page.locator('#now button').count(),0)
    const count=await page.evaluate(width=>{
      let checked=0;
      const check=()=>{if(document.documentElement.scrollWidth>width+1)throw Error('horizontal overflow '+width+' '+state.rule+' '+state.t)}
      reset()
      for(const node of document.querySelectorAll('input,select'))if(!node.labels.length)throw Error('missing label')
      for(const rule of rules)for(const min of [0,1,2,3])for(const n of [1,41,500,2250,3173]){
        el('rule').value=rule; el('floor').value=min; el('threshold').value=n; render()
        check();checked++
      }
      reset()
      const first=chooser.value;
      document.querySelector('.mark').dispatchEvent(new Event('click'))
      if(chooser.value===first)throw Error('map selection')
      for(const r of data.rows){
        chooser.value=r.id; show()
        if(!el('focusInfo').textContent.includes(r.id))throw Error('missing '+r.id)
        check();checked++
      }
      return checked
    },width)
    assert.strictEqual(count,306)
    console.log(width,count,'views passed')
  }
  assert.deepStrictEqual(errs,[]); console.log('No page errors or external requests.')
 } finally {await app.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
