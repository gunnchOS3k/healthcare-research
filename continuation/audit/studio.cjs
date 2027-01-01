const {chromium}=require('playwright'), path=require('path'),fs=require('fs'),assert=require('assert'),{pathToFileURL,fileURLToPath}=require('url')
;(async()=>{
 const app=await chromium.launch({executablePath:process.env.CHROME_PATH||'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless:true})
 try{
 const page=await app.newPage({viewport:{width:1366,height:900},acceptDownloads:true})
 let errs=[];page.on('pageerror',e=>errs.push(e.message));page.on('request',r=>{if(r.url().startsWith('http'))errs.push('online '+r.url())})
 let root=path.resolve(__dirname,'../labs')
 await page.goto(pathToFileURL(path.join(root,'index.html')).href)
 await page.waitForSelector('#values strong',{timeout:4000})
 for(let width of [1366,390]){
  await page.setViewportSize({width,height:880})
  const r=await page.evaluate((width)=>{
   let errors=[],tested=0,local=new Set();let check=(x,msg)=>{if(!x)errors.push(msg)}
   for(let x of [...P,center,feedback,...seminars]){
    openLab(x)
    let n=x.names.length
    for(let r of (width>400?x.rows:[x.rows[0],x.rows.at(-1)])){
      selects.forEach((s,i)=>s.value=r[i]);result()
      let cells=[...$('values').querySelectorAll('strong')].map(e=>e.textContent)
      check(JSON.stringify(cells)===JSON.stringify(r.slice(n).map((v,i)=>v===''?'Not available':String(v)==='-1'&&Object.hasOwn(x.codes||{},x.labs[i])?x.codes[x.labs[i]]:display(v))),x.id+' cells');tested++
    }
    $('pin').click();$('invalid').click();check(!$('values').children.length&&$('alert').textContent,x.id+' invalid')
    $('reset').click();check(shown===x.rows[0],x.id+' reset')
    if(x.drill){
      $('practice-talk').click();
      check(hearing.open&&$('cue').textContent.includes(x.question),x.id+' talk');
      $('tick').click();$('tick').click();check(interval===null,x.id+' clock');
      for(let j=0;j<4;j++){
        check(hearing.scrollWidth<=hearing.clientWidth+1&&phase===j,x.id+' talk '+j);
        if(j===2)check($('cue').textContent.includes(x.objection),x.id+' challenge');
        $('advance').click()
      }
      check(!hearing.open,x.id+' finish');
      $('reading').open=true;$('tryA').click();check(pin===x.rows[x.drill.start],x.id+' pin');
      $('tryB').click();check(shown===x.rows[x.drill.finish],x.id+' change');
      $('guess').value='invalid example';$('check').click();check(!$('hint').textContent.includes('matches.'),x.id+' bad response');
      let col=x.names.length+x.labs.indexOf(x.drill.field)
      let ans=x.drill.kind==='number'?(Number(shown[col])-Number(pin[col])):shown[col];
      $('guess').value=ans;$('check').click();check($('hint').textContent.includes('matches.'),x.id+' response '+ans+' '+x.drill.answer);
      check(document.documentElement.scrollWidth<=width+1,x.id+' tutor overflow');
      $('invalid').click();check(!$('hint').textContent,x.id+' stale answer');
      $('check').click();check(!$('hint').textContent.includes('matches.'),x.id+' missing reading');
      $('reset').click();$('tryB').click();$('guess').value=ans;$('check').click();
      check(!$('hint').textContent.includes('matches.'),x.id+' skipped first case');
      $('reset').click();check(!$('guess').value&&!$('hint').textContent,x.id+' clear');
    }
    for(let b of ['Experiment','Seven stages',...(x.steps?['Rebuild']:[]),'Board brief','Answer key']){
      switchTab(b);check(document.documentElement.scrollWidth<=width+1,x.id+' '+b+' overflow '+document.documentElement.scrollWidth)
      for(let a of document.links)if(!a.hidden&&a.protocol==='file:')local.add(a.href.split('#')[0])
      if(b!=='Experiment')check($('prose').textContent.length>95,x.id+' '+b)
    }
   }
   return {errors:errors.slice(0,12),tested,ids:P.length,links:[...local]}
  },width);
  let missing=r.links.map(v=>fileURLToPath(v)).filter(v=>!fs.existsSync(v));
  r.count=r.links.length;delete r.links;
  if(missing.length){console.log('missing',missing.length,missing.slice(0,5));throw Error('unresolved study links')}
  console.log(width,JSON.stringify(r));assert(!r.errors.length&&r.ids===120)
  for(let id of await page.evaluate(()=>seminars.map(x=>x.id))){
    await page.locator('#seminar').selectOption(id)
    assert(await page.evaluate(()=>current===seminars.find(e=>e.id===location.hash.slice(1))))
    let [d]=await Promise.all([page.waitForEvent('download'),page.locator('#csv').click()])
    assert(fs.readFileSync(await d.path()).equals(fs.readFileSync(fileURLToPath(await page.locator('#csv').evaluate(e=>e.href)))))
    if(await page.evaluate(()=>!!current.packet)){
      let [kit]=await Promise.all([page.waitForEvent('download'),page.locator('#kit').click()])
      assert(fs.readFileSync(await kit.path()).equals(fs.readFileSync(fileURLToPath(await page.locator('#kit').evaluate(e=>e.href)))))
    }
    await page.locator('#seminar').selectOption('')
    assert(await page.evaluate(()=>P.includes(current)))
  }
  const [packet]=await Promise.all([page.waitForEvent('download'),page.locator('#committee').click()])
  assert(fs.readFileSync(await packet.path()).equals(fs.readFileSync(path.join(root,'../career/committee/Committee-practice.zip'))))
  let [kits]=await Promise.all([page.waitForEvent('download'),page.locator('#allkits').click()])
  assert(fs.readFileSync(await kits.path()).equals(fs.readFileSync(path.join(root,'../learning/Independent-practice.zip'))))
  await page.locator('#q').fill('HF-02');await page.locator('#list button').first().focus();await page.keyboard.press('Enter')
  await page.screenshot({path:path.join(process.env.CHECK_DIR||'/tmp','private-health-'+width+'.png')})
  let [download]=await Promise.all([page.waitForEvent('download'),page.locator('#kit').click()])
  assert(fs.readFileSync(await download.path()).equals(fs.readFileSync(path.join(root,'HF-02','practice.zip'))))
  await page.locator('aside summary').click();await page.locator('#add').click();await page.locator('#stage').selectOption('Extend')
  assert((await page.locator('#queue').textContent()).includes('HF-02 · Extend'))
  await page.locator('aside summary').click()
 }
 await page.setViewportSize({width:710,height:940});await page.emulateMedia({media:'print'});
 let printed=await page.evaluate(()=>{
   document.body.classList.add('print-brief')
   let sizes=P.map(x=>{openLab(x);switchTab('Board brief');return [x.id,document.body.scrollWidth,document.body.offsetHeight]})
   return {violations:sizes.filter(v=>v[2]>940||v[1]>710).slice(0,8),largest:Math.max(...sizes.map(v=>v[2])),checked:sizes.length}
 });console.log('print',printed);assert(!printed.violations.length)
 assert.deepStrictEqual(errs,[]); console.log('No network requests, uncaught errors or result mismatches.')
 }finally{await app.close()}
})().catch(e=>{console.error(e.message);process.exitCode=1})
