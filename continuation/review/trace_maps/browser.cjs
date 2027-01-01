const {chromium}=require('playwright'),path=require('path'),fs=require('fs'),assert=require('assert'),{pathToFileURL,fileURLToPath}=require('url')
;(async()=>{
 const app=await chromium.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless:true})
 try{
 const page=await app.newPage({acceptDownloads:true})
 let errors=[];page.on('pageerror',e=>errors.push(e.message));page.on('request',r=>{if(!r.url().startsWith('file:'))errors.push(r.url())})
 for(let name of ['.','../exchange_rates']){
  await page.goto(pathToFileURL(path.join(__dirname,name,'index.html')).href)
  for(let a of await page.locator('a').all())assert(fs.existsSync(fileURLToPath(await a.evaluate(r=>r.href))))
  for(let width of [1366,390,320]){
   await page.setViewportSize({width,height:920})
   const result=await page.evaluate(width=>{
    function fit(){if(document.documentElement.scrollWidth>width+1)throw Error('overflow '+width)}
    fit()
    if(!document.getElementById('routes')){
      if(document.querySelectorAll('.row').length!==12||document.querySelectorAll('.blank').length!==4)throw Error('screens')
      return '12 survey rows'
    }
    let n=0,m=0
    for(let r of data.routes.filter(x=>x.setting.endsWith('1'))){
      let [s,p]=r.setting.split('-');$('staff').value=s;$('space').value=p;$('request').value=r.id;show()
      const cards=[...$('routes').children]
      if(cards.length!==2||cards[0].querySelector('h3').textContent!==r.wait+' minutes waiting')throw Error('routes')
      for(let card of cards)if(card.querySelectorAll('li').length!==7)throw Error('missing step')
      if(/NaN|undefined|Infinity/.test($('summary').textContent))throw Error('bad value')
      fit();n++
    }
    for(let a of $('visit').options)for(let b of $('probe').options)for(let c of $('cost').options){
      $('visit').value=a.value;$('probe').value=b.value;$('cost').value=c.value;forms()
      if($('flows').children.length!==3)throw Error('steps')
      if((c.value==='2.75')!==$('total').textContent.includes('Equal effort'))throw Error('effort')
      if(b.value==='original'){
        let expected=a.value==='v2'||a.value==='v4'?1:0
        if(($('flows').textContent.match(/language discrepancy/g)||[]).length!==expected)throw Error('audit')
      }
      fit();m++
    }
    return [n,m]
   },width)
   console.log(width,result)
  }
  if(name!=='.')continue
  await page.click('#reset');assert((await page.locator('#summary').textContent()).includes('-23 minutes'))
  await page.click('#blank');assert((await page.locator('#flows').textContent()).includes('Enter Arabic'))
  for(let a of await page.locator('[download]').all()){
   let [d]=await Promise.all([page.waitForEvent('download'),a.click()])
   assert(fs.readFileSync(await d.path()).equals(fs.readFileSync(fileURLToPath(await a.evaluate(r=>r.href)))))
  }
 }
 assert.deepStrictEqual(errors,[]);console.log('Links and downloads verified. No errors or external requests.')
 }finally{await app.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
