const {chromium}=require('playwright'), path=require('path'),fs=require('fs'),assert=require('assert'),{pathToFileURL,fileURLToPath}=require('url')
;(async()=>{
 const app=await chromium.launch({executablePath:process.env.CHROME_PATH||'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless:true})
 try{
 const page=await app.newPage({viewport:{width:1366,height:900},acceptDownloads:true,offline:true})
 let errs=[];page.on('pageerror',e=>errs.push(e.message));page.on('request',r=>{if(r.url().startsWith('http'))errs.push('online '+r.url())})
 let root=path.resolve(__dirname,'../center/intake')
 await page.goto(pathToFileURL(path.join(root,'explore.html')).href)
 for(let width of [1366,390]){
  await page.setViewportSize({width,height:880})
  await page.click('#reset')
  const r=await page.evaluate(()=>{
    let checks=0,errors=[]
    function check(x,msg){checks++;if(!x)errors.push(msg)}
    function set(k,x){id(k).value=x;id(k).dispatchEvent(new Event('input'))}
    for(const r of data.contrasts){
        set('e',r.early);set('n',r.n);set('s',255);set('g',r.gate);set('fee',96)
        const match=d=>d.early===r.early&&d.n===r.n
        const pair=data.paired.find(d=>match(d)&&d.seed==='255')
        const txt=id('contrasts').textContent
        check(txt.includes(fmt(r.mean_min)+' min')&&txt.includes('Stream 255 gives '+fmt(pair[r.gate+'_min'])),'pair')
        check(id('raw').querySelectorAll('tbody tr').length===256&&id('contrasts').querySelectorAll('svg circle').length===514,'points')
        check(id('price').textContent.includes(usd(r.tie_cart_day)),'fee')
        for(const p of data.policies.filter(x=>match(x)&&x.gate===r.gate))check(id('plans').textContent.includes(usd(+p.full_cost)),p.plan)
        set('fee',0)
        const cart=data.policies.find(x=>match(x)&&x.gate===r.gate&&x.plan==='cart')
        check(id('plans').textContent.includes(usd(+cart.full_cost-96*cart.cleaning_days)),'free cart')
        check(document.body.scrollWidth<=innerWidth,'horizontal')
    }
    for(const r of data.choices){
        set('w',r.width);set('b',r.reserve)
        const txt=id('outcome').children[+(r.gate==='linked')].textContent
        check(txt.includes(names[r.choice]),'rule')
        check(r.choice==='hold'?txt.includes('No plan'):txt.includes(usd(+r.test_usd))&&txt.includes(fmt(r.test_min)),'result')
    }
    set('s',256);check(id('error').textContent.length>0,'stream validation')
    set('fee',-1);check(!id('plans').children.length,'fee validation')
    set('b',1.5);check(!id('outcome').children.length,'reserve validation')
    id('reset').click();check(val('s')===0&&val('b')===4506&&val('w')===30&&id('price').textContent.includes('$37.54'),'reset')
    return {checks,errors}
  })
  console.log(width,JSON.stringify(r).slice(0,290));assert.deepEqual(r.errors,[])
 }
 for (let link of await page.locator('a').all()){
   const file=fileURLToPath(await link.evaluate(e=>e.href));assert(fs.existsSync(file))
   if((await link.getAttribute('download'))!==null){
      const [download]=await Promise.all([page.waitForEvent('download',{timeout:3000}),link.click()])
      assert(fs.readFileSync(await download.path()).equals(fs.readFileSync(file)))
   }
 }
 assert.deepEqual(errs,[]);console.log('Offline links and download bytes passed')
 }finally{await app.close()}
})().catch(e=>{console.error(e);process.exit(1)})
