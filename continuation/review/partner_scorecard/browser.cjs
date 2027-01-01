const {chromium}=require('playwright'),path=require('path'),assert=require('assert'),{pathToFileURL}=require('url')
;(async()=>{
 const app=await chromium.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless:true})
 try{
 const page=await app.newPage()
 const errs=[]
 page.on('pageerror',e=>errs.push(e.message))
 page.on('request',r=>{if(!r.url().startsWith('file:'))errs.push('unexpected '+r.url())})
 page.on('console',m=>{if(m.type()==='error')errs.push(m.text())})
 await page.goto(pathToFileURL(path.join(__dirname,'index.html')).href)
 for(const width of [1366,390,320]){
   await page.setViewportSize({width,height:890})
   await page.locator('#reset').click()
   const read=async id=>page.locator('#'+id).innerText()
   assert((await read('left')).includes('4,664'))
   assert((await read('right')).includes('5,608'))
   assert.strictEqual(await read('both'),'2,070')
   assert.strictEqual(await read('shared'),'0 to 2,070')
   assert.strictEqual(await read('extra'),'734 to 2,804')
   assert((await read('pool')).includes('$40,000 over budget'))
   await page.selectOption('#rate','100')
   assert.strictEqual(await read('extra'),'3,538')
   await page.locator('#swap').click()
   assert.strictEqual(await read('extra'),'2,594')
   await page.selectOption('#window','evening')
   assert.strictEqual(await page.locator('#second').inputValue(),'none')
   assert((await read('notice')).includes('unavailable'))
   assert((await read('right')).includes('Undefined'))
   await page.locator('#closure').click()
   assert((await read('right')).includes('23.71%'))
   await page.locator('#equity').click()
   assert.strictEqual(await read('both'),'3,901')
   assert((await read('right')).includes('38.06%'))
   await page.selectOption('#budget','60000')
   assert((await read('summary')).startsWith('Neither'))
   await page.selectOption('#rate','0')
   assert.strictEqual(await read('shared'),'0')
   await page.selectOption('#first','none')
   await page.selectOption('#second','none')
   assert.strictEqual(await read('both'),'0')
   assert.strictEqual(await read('onlyB'),'0')
   await page.locator('summary').focus()
   await page.keyboard.press('Enter')
   const count=await page.evaluate(width=>{
     if(!document.querySelector('details').open)throw Error('keyboard disclosure')
     for(const s of document.querySelectorAll('select'))if(!s.labels.length)throw Error('label')
     let n=0
     for(const [group,plans] of Object.entries(data)){
       for(let j=0;j<plans.length;j++){
         example(group.slice(0,-2),group.slice(-2),120000,plans[j].name,plans[plans.length-1-j].name,75)
         if(document.documentElement.scrollWidth>width+1)throw Error('overflow '+width+' '+group+' '+j)
         if(el('left').querySelector('.big').textContent!==plans[j].add.toLocaleString('en-US'))throw Error('wrong result')
         n++
       }
     }
     return n
   },width)
   await page.locator('summary').focus()
   await page.keyboard.press('Enter')
   assert.strictEqual(count,144)
   console.log(width,count,'layouts and paired controls passed')
 }
 assert.deepStrictEqual(errs,[]);console.log('No external requests or page errors.')
 }finally{await app.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
