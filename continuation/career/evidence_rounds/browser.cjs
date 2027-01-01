const {chromium}=require('playwright'),path=require('path'),fs=require('fs'),assert=require('assert'),{pathToFileURL,fileURLToPath}=require('url')
;(async()=>{
 const app=await chromium.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless:true})
 try{
 const page=await app.newPage({acceptDownloads:true})
 let errors=[];page.on('pageerror',e=>errors.push(e.message));page.on('request',r=>{if(!r.url().startsWith('file:'))errors.push(r.url())})
 for(let width of [1366,390,320]){
  await page.setViewportSize({width,height:920})
  await page.goto(pathToFileURL(path.join(__dirname,'index.html')).href)
  let keys=[[15.8,1024,1],[34.7,34.69,0],[96.1,32,2],[3.13,82,1]]
  for(let [i,[x,y,j]] of keys.entries()){
   await page.locator('nav button').nth(i).click()
   assert(fs.existsSync(fileURLToPath(await page.locator('#evidence').evaluate(a=>a.href))))
   let button=page.locator('button[type=submit]')
   await button.click()
   assert((await page.locator('#feedback').textContent()).includes('Enter both'))
   await page.fill('#a0','0');await page.fill('#a1','0')
   await page.locator('input[type=radio]').nth((j+1)%3).check()
   await button.click();assert.equal(await page.locator('#feedback .miss').count(),3)
   await page.fill('#a0',String(x));await page.fill('#a1',String(y))
   await page.locator('input[type=radio]').nth(j).check()
   await page.locator('#a1').press('Enter')
   assert.equal(await page.locator('#feedback .hit').count(),3)
   assert(await page.evaluate(w=>document.documentElement.scrollWidth<=w+1,width))
   await page.click('#next')
  }
  assert.equal(await page.inputValue('#a0'),'15.8')
  await page.fill('#a0','1e2');await page.locator('button[type=submit]').click()
  assert((await page.locator('#feedback').textContent()).includes('Enter both'))
  await page.click('#reset');assert.equal(await page.inputValue('#a0'),'')
  assert.equal(await page.locator('input:checked').count(),0)
  console.log(width,'4 cases, missing, wrong, correct, changed, reset and retained state')
 }
 let [d]=await Promise.all([page.waitForEvent('download'),page.locator('[download]').click()])
 assert(fs.readFileSync(await d.path()).equals(fs.readFileSync(path.join(__dirname,'First-attempt.zip'))))
 assert.deepStrictEqual(errors,[]);console.log('Download verified. No errors or external requests.')
 }finally{await app.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
