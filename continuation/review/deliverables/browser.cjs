const {chromium}=require('playwright'),path=require('path'),fs=require('fs'),assert=require('assert'),{pathToFileURL,fileURLToPath}=require('url')
;(async()=>{
 const app=await chromium.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless:true})
 try{
 const page=await app.newPage({acceptDownloads:true})
 let errors=[];page.on('pageerror',e=>errors.push(e.message));page.on('request',r=>{if(!r.url().startsWith('file:'))errors.push(r.url())})
 const base=pathToFileURL(path.join(__dirname,'index.html')).href
 await page.goto(base+'#HI-04')
 assert((await page.locator('#record').textContent()).includes('HI-04'))
 for(let width of [1366,390,320]){
  await page.setViewportSize({width,height:920})
  let out=await page.evaluate(width=>{
    clearAll()
    let links=new Set(),count=0
    for(let x of data){
      draw(x)
      for(let a of document.querySelectorAll('details'))a.open=true
      if(!document.getElementById('record').textContent.includes(x.deliverable))throw Error('output '+x.id)
      if(document.documentElement.scrollWidth>width+1)throw Error('layout '+width+' '+x.id)
      if(document.querySelectorAll('button[aria-pressed=true]').length!==1)throw Error('selection')
      for(let a of document.links)links.add(a.href)
      count++
    }
    for(let [key,n] of Object.entries({partial:5,present:115,supplemented:5,open:0})){
      $('state').value=key;filter()
      if(shown.length!==n)throw Error('filter '+key)
    }
    clearAll()
    for(let [area,n] of Object.entries({Executive:60,Population:25,Informatics:30,Biomedical:5})){
      $('area').value=area;filter()
      if(shown.length!==n)throw Error('area '+area)
    }
    clearAll()
    return [count,[...links]]
  },width)
  for(let link of out[1])assert(fs.existsSync(fileURLToPath(link)),link)
  console.log(width,out[0],out[1].length,'distinct links, filters and expanded keys')
 }
 await page.fill('#q','FS-04')
 assert((await page.locator('#record h2').textContent()).length>2)
 await page.fill('#q','xxxxxx_nonmatched');assert(await page.locator('#next').isDisabled())
 await page.click('#clear')
 await page.click('#next');assert((await page.locator('#record').textContent()).includes('HF-01'))
 await page.click('#prev');assert((await page.locator('#record').textContent()).includes('HA-01'))
 for(let a of await page.locator('[download]').all()){
  let [d]=await Promise.all([page.waitForEvent('download'),a.click()])
  assert(fs.readFileSync(await d.path()).equals(fs.readFileSync(fileURLToPath(await a.evaluate(r=>r.href)))))
 }
 assert.deepStrictEqual(errors,[]);console.log('Navigation and downloads match. No page errors or outside requests.')
 }finally{await app.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
