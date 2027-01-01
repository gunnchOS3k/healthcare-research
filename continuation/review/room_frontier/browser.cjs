const {chromium}=require('playwright'), path=require('path'), fs=require('fs'), assert=require('assert/strict'), {pathToFileURL,fileURLToPath}=require('url');
(async()=>{
 const app=await chromium.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless:true});
 try{
  const p=await app.newPage();
  const err=[];
  p.on('pageerror',e=>err.push(e.message));
  p.on('request',r=>{if(!r.url().startsWith('file:'))err.push(r.url())});
  await p.goto(pathToFileURL(path.join(__dirname,'index.html')).href);
  for(const url of await p.locator('a[href]').evaluateAll(a=>a.map(x=>x.href.split('#')[0])))assert(fs.existsSync(fileURLToPath(url)),url);
  const n=await p.evaluate(()=>{
    const totals=['scheduled','cancelled','overtime','blocked','delay','displacement'];
    let count=0;
    for(const row of data.rows){
      const sums=Object.fromEntries(totals.map(k=>[k,0]));
      for(const day of data.days[row.sample]){
        const events=simulate(day,row.beds,row.buffer,row.pairing==='rotated');
        const done=events.filter(e=>e.status==='done');
        sums.scheduled+=day.length;
        sums.cancelled+=day.length-done.length;
        sums.overtime+=Math.max(0,done[done.length-1].ready-480);
        for(const e of done)for(const k of totals.slice(3))sums[k]+=e[k];
        count++;
      }
      if(totals.some(k=>sums[k]!==row[k]))throw Error('event mismatch');
    }
    return count;
  });
  assert.equal(n,14400);console.log(n,'browser lists reconciled');
  for(const width of [1366,390,320]){
   await p.setViewportSize({width,height:800});
   await p.click('#reset');
   assert.deepEqual(await p.locator('#dual strong').allTextContents(),['15 min','0 min']);
   assert.match(await p.innerText('#range3'),/1815\/43 to 118/);
   await p.click('#blocked');assert.match(await p.innerText('#guide'),/25 min scores lowest/);
   await p.click('#tie');assert.match(await p.innerText('#guide'),/15 or 20 min tie/);
   await p.focus('#cancel');await p.keyboard.press('ArrowRight');
   assert.match(await p.innerText('#guide'),/20 min scores lowest/);
   await p.click('#winner');assert.equal(await p.inputValue('#buffer'),'20');
   await p.click('#original');assert.match(await p.innerText('#trace'),/187|Bed 1 from 282 to 424/);
   const count=await p.evaluate(()=>{
    let n=0;
    for(const row of data.rows)for(const clock of ['delay','displacement']){
     for(const id of ['sample','beds','pairing','buffer'])by(id).value=row[id];
     by('clock').value=clock;by('start').value=1;by('day').value=(n%200)+1;update();
     if(document.documentElement.scrollWidth>innerWidth+1)throw Error('width '+innerWidth+' '+caption());
     if(document.querySelectorAll('.event').length!==data.days[row.sample][n%200].length||!by('body').querySelector('.winner'))throw Error('missing');
     if(/undefined|NaN/.test(document.body.innerText))throw Error('bad value');
     n++;
    }
    return n;
   });
   console.log(width,count,'states + preset and keyboard checks');
  }
  assert.deepEqual(err,[]);
 }finally{await app.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
