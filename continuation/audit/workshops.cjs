const {chromium}=require('playwright'),path=require('path'),fs=require('fs'),assert=require('assert'),{pathToFileURL,fileURLToPath}=require('url')
const cp=require('child_process'),os=require('os')
;(async()=>{
 const src=path.resolve(__dirname,'../learning/workshops')
 const temp=fs.mkdtempSync(path.join(os.tmpdir(),'case-audit-'))
 const app=await chromium.launch({executablePath:process.env.CHROME_PATH||'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless:true})
 try{
 cp.execFileSync('/usr/bin/unzip',['-q',path.join(src,'Independent-workshops.zip'),'-d',temp])
 const page=await app.newPage({acceptDownloads:true,offline:true})
 let errors=[];page.on('pageerror',e=>errors.push(e.message));page.on('request',r=>{if(!r.url().startsWith('file:'))errors.push(r.url())})
 for(let folder of [src,temp]){
  await page.goto(pathToFileURL(path.join(folder,'index.html')).href)
  const packets=await page.evaluate(()=>[...document.querySelectorAll('article a')].map(x=>x.href))
  assert.equal(packets.length,139);assert.equal(new Set(packets).size,71)
  for(let url of packets)assert(fs.existsSync(fileURLToPath(url)),url)
  for(let width of [1366,390,320]){
    await page.setViewportSize({width,height:850})
    const counts=await page.evaluate(()=>{
      const fits=()=>document.documentElement.scrollWidth<=innerWidth+1
      let n=0;if(!fits())throw Error('overview visible width')
      for(let op of Array.from(el('area').options).slice(1)){
        el('area').value=op.value;draw();n+=el('list').children.length
        if(!fits())throw Error('area '+op.value)
      }
      el('clear').click();return n
    })
    assert.equal(counts,139)
    await page.fill('#query','ex-01');assert((await page.locator('article').count())>=3)
    await page.fill('#query','nonsense_no_such_match');assert.equal(await page.locator('article').count(),0)
    await page.click('#clear');assert.equal(await page.locator('article').count(),139)
    await page.fill('#query','FeeClock');assert.equal(await page.locator('article').count(),1)
    await page.click('#clear')
  }
  if(folder===src){
    const links=page.locator('a[download]'),seen=new Set()
    for(let i=0;i<await links.count();i++){
      const item=links.nth(i),file=fileURLToPath(await item.evaluate(e=>e.href))
      if(seen.has(file))continue
      const [dl]=await Promise.all([page.waitForEvent('download',{timeout:4000}),item.click({timeout:4000})])
      assert(fs.readFileSync(await dl.path()).equals(fs.readFileSync(file)),file);seen.add(file)
    }
    assert.equal(seen.size,73);console.log('Local downloads verified',seen.size)
  }else{
    for(let url of new Set(packets)){
      await page.goto(url)
      const r=await page.evaluate(()=>({width:document.documentElement.scrollWidth,sections:document.querySelectorAll('section').length,hrefs:[...document.links].map(x=>x.href)}))
      assert(r.width<=321&&r.sections>0,url)
      for(let p of r.hrefs)assert(fs.existsSync(fileURLToPath(p)),p)
    }
    console.log('Extracted pages verified',new Set(packets).size)
  }
 }
 assert.deepEqual(errors,[]);console.log('139 entries, 3 viewport widths, no external requests.')
 }finally{await app.close();fs.rmSync(temp,{recursive:true,force:true})}
})().catch(e=>{console.error(e);process.exit(1)})
