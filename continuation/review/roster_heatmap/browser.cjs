const {chromium}=require('playwright'), path=require('path'), fs=require('fs'), assert=require('assert/strict'), {pathToFileURL,fileURLToPath}=require('url');
(async()=>{
 const app=await chromium.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless:true});
 try{
  const page=await app.newPage();
  const errors=[];
  page.on('pageerror',e=>errors.push(e.message));
  page.on('request',r=>{if(!r.url().startsWith('file:'))errors.push(r.url())});
  await page.goto(pathToFileURL(path.join(__dirname,'index.html')).href);
  for(const url of await page.locator('a[href$=".csv"]').evaluateAll(a=>a.map(x=>x.href)))assert(fs.existsSync(fileURLToPath(url)),url);
  for(const width of [1366,390,320]){
   await page.setViewportSize({width,height:850});
   await page.click('#trade');
   assert.match(await page.innerText('#headline'),/more for RN/);
   assert.match(await page.innerText('#cards'),/15.70/);
   await page.focus('.cell[tabindex="0"]');await page.keyboard.press('End');
   assert.match(await page.innerText('#readout'),/Hour 12 /);
   await page.keyboard.press('ArrowLeft');assert.match(await page.innerText('#readout'),/Hour 11 /);
   await page.keyboard.press('Home');assert.match(await page.innerText('#readout'),/Hour 1 /);
   await page.click('#carry');assert.match(await page.innerText('#calc'),/2.36 left/);
   await page.selectOption('#day','1');assert.match(await page.innerText('#calc'),/3 entering \+ 7 new/);
   await page.click('#relief');assert.match(await page.innerText('#headline'),/Shorter waits in both/);
   const count=await page.evaluate(()=>{
    let n=0;
    for(const dep of ['West','East'])for(const wave of ['base','late wave'])for(const plan of names)for(const field of ['slots','queue','gap']){
     el('dept').value=dep;el('wave').value=wave;el('field').value=field;el('b').value=plan;render();
     if(document.documentElement.scrollWidth>innerWidth+1||Array.from(document.querySelectorAll('.cell span')).some(c=>c.scrollWidth>c.clientWidth+1))throw Error('Overflow '+[innerWidth,dep,wave,plan,field]);
     if(document.querySelectorAll('.cell').length!==24||document.querySelectorAll('.cell[tabindex="0"]').length!==2||el('rows').children.length!==6)throw Error('Missing data');
     if(/undefined|NaN/.test(document.body.innerText))throw Error('Undefined value');
     n++;
    }
    return n;
   });
   console.log(width,count,'map states and three examples');
  }
  assert.deepEqual(errors,[]);
 }finally{await app.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
