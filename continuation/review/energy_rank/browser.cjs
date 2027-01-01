const {chromium}=require('playwright'),path=require('path'),assert=require('assert'),{pathToFileURL}=require('url')
;(async()=>{
 const app=await chromium.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless:true})
 try {
  const page=await app.newPage()
  const errors=[]
  page.on('pageerror',e=>errors.push(e.message))
  page.on('request',r=>{if(!r.url().startsWith('file:'))errors.push(r.url())})
  page.on('console',m=>{if(m.type()==='error')errors.push(m.text())})
  await page.route(/^https?:/,route=>route.abort())
  for(const width of [1366,390,320]){
    await page.setViewportSize({width,height:870})
    await page.goto(pathToFileURL(path.join(__dirname,'results/comparison.html')).href)
    await page.locator('nav a[href="#c6500f0"]').click()
    assert(page.url().endsWith('#c6500f0'))
    const plans=page.locator('#c6500f0 details')
    assert(await plans.first().locator('table').first().isVisible())
    assert((await plans.first().innerText()).includes('$2,655.00'))
    const later=plans.nth(2)
    await later.locator('summary').focus()
    await page.keyboard.press('Enter')
    assert(await later.locator('table').first().isVisible())
    assert((await later.innerText()).includes('$9,226.50'))
    await page.locator('#c6500f0 a').click()
    await page.locator('nav a[href="#c9500f0"]').click()
    assert((await page.locator('#c9500f0 table').first().innerText()).includes('hall → garage'))
    const counts=await page.evaluate(width=>{
      const check=(v,s)=>{if(!v)throw new Error(s)}
      const amount=v=>Number(v.replaceAll(',','').replace('$',''))
      const cents=s=>Math.round(amount(s)*100)
      const panels=document.querySelectorAll('details')
      let n=0
      for(const d of panels){
        d.open=true
        const [budget,ranking]=d.querySelectorAll('table')
        const ledger=[...budget.tBodies[0].rows].map(r=>[...r.cells].map(c=>c.textContent))
        check(ledger.length===6,'area count')
        const totals=ledger.pop()
        for(let i=2;i<8;i++){
          const value=i>=5?cents:amount
          check(ledger.reduce((a,r)=>a+value(r[i]),0)===value(totals[i]),'ledger total')
        }
        check(amount(totals[2])-amount(totals[3])===amount(totals[4]),'kWh balance')
        check(cents(totals[5])-cents(totals[6])===cents(totals[7]),'charge balance')
        const rows=[...ranking.tBodies[0].rows]
        for(const [i,row] of rows.entries()){
          check(Number(row.cells[0].textContent)===i+1,'rank sequence')
          check(amount(row.cells[6].textContent)*15===cents(row.cells[7].textContent),'price')
          n++
        }
        check(rows[0].cells[6].textContent===totals[4],'winner')
      }
      check(document.documentElement.scrollWidth<=width+1,'page overflow '+width)
      return [panels.length,n,document.querySelectorAll('table').length]
    },width)
    assert.deepStrictEqual(counts,[108,1320,225])
    console.log(width,'px • 108 budgets, 1,320 ranks and 225 tables passed')
  }
  assert.deepStrictEqual(errors,[])
  console.log('No page errors or external requests.')
 } finally {await app.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
