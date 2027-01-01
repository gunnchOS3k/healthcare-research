const {chromium}=require('playwright'),path=require('path'),assert=require('assert'),{pathToFileURL}=require('url')
;(async()=>{
 const app=await chromium.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless:true})
 try {
  const page=await app.newPage()
  const errors=[]
  page.on('pageerror',e=>errors.push(e.message))
  page.on('request',r=>{if(!r.url().startsWith('file:'))errors.push(r.url())})
  page.on('console',m=>{if(m.type()==='error')errors.push(m.text())})
  await page.goto(pathToFileURL(path.join(__dirname,'results/index.html')).href)
  for(const width of [1366,390,320]){
    await page.setViewportSize({width,height:870})
    await page.click('#reset')
    const text=async sel=>page.locator(sel).innerText()
    assert((await text('#compare')).includes('down 165'))
    assert((await text('#ready')).includes('3,715'))
    assert((await text('#first')).includes('40 minutes late'))
    await page.selectOption('#route','local_delay')
    await page.selectOption('#staff','2')
    assert((await text('#compare')).includes('up 55'))
    await page.selectOption('#case','Q11')
    assert((await text('#pairCases')).includes('censored'))
    await page.locator('#ready summary').focus()
    await page.keyboard.press('Enter')
    assert(await page.locator('#ready table').isVisible())
    const views=await page.evaluate(width=>{
      const check=(v,s)=>{if(!v)throw new Error(s)}
      for(const s of document.querySelectorAll('select'))check(s.labels.length,s.id)
      let count=0
      for(const opt of el('route').options)for(const w of ['1','2'])for(const t of ['480','960','1440']){
        el('route').value=opt.value;el('staff').value=w;el('cut').value=t;render()
        for(const node of document.querySelectorAll('details'))node.open=true
        for(const rule of ['ready','opened']){
          const d=take('decisions',rule)[0]
          check(el(rule).querySelector('.big').textContent===d.closed_now+' / 12','wrong state')
          check(el(rule).querySelectorAll('tbody tr').length===take('risk',rule).length,'wrong risk')
        }
        for(const option of el('case').options){
          el('case').value=option.value;selectCase()
          check(el('first').textContent.startsWith(option.value),'case mismatch')
          for(const [i,rule] of ['ready','opened'].entries()){
            const r=take('cases',rule).find(q=>q.case===option.value)
            check(el('pairCases').children[i].querySelector('p').textContent===state[r.state],'wrong status')
          }
          check(document.documentElement.scrollWidth<=width+1,'width '+width+' at '+[opt.value,w,t,option.value])
          count++
        }
      }
      reset()
      return count
    },width)
    assert.strictEqual(views,360)
    console.log(width,views,'paired views passed')
  }
  assert.deepStrictEqual(errors,[]);console.log('No page errors or external requests.')
 } finally {await app.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
