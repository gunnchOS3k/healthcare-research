const {chromium}=require('playwright'), path=require('path'),fs=require('fs'),assert=require('assert'),{pathToFileURL,fileURLToPath}=require('url')
;(async()=>{
 const app=await chromium.launch({executablePath:process.env.CHROME_PATH||'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless:true})
 try{
 for(let width of [1366,390,320]){
 const page=await app.newPage({viewport:{width:1366,height:900},acceptDownloads:true})
 let errs=[];page.on('pageerror',e=>errs.push(e.message));page.on('request',r=>{if(r.url().startsWith('http'))errs.push('online '+r.url())})
 let root=path.resolve(__dirname,'../labs')
 await page.goto(pathToFileURL(path.join(root,'../review/primary/index.html')).href+'#A02')
 assert((await page.locator('#tag').textContent()).includes('A02'))
 await page.locator('#find').fill('D01');await page.locator('#items button').first().focus();await page.keyboard.press('Enter')
 assert((await page.locator('#tag').textContent()).includes('D01'))
 await page.locator('#find').fill('')
  await page.setViewportSize({width,height:830})
  for(let file of ['current.csv','current.bib','locations.csv']){
   console.log('Checking file',file);let [d]=await Promise.all([page.waitForEvent('download',{timeout:5500}),page.locator(file==='current.bib'?'a[download="current.bib"]':'a[download][href="'+file+'"]').click()])
   assert(fs.readFileSync(await d.path()).equals(fs.readFileSync(path.join(root,'../review/primary',file))))
  }
  let test=await page.evaluate(()=>{
   let links=new Set(),numbers=[],checked=0
   const expect=(flag,msg)=>{if(!flag)throw new Error(msg)}
   by('depth').value=by('find').value='';filter()
   for(let x of rows){
    const b=[...by('items').children].find(b=>b.dataset.id===x.id)
    b.click()
    expect(by('worksheet').hash==='#'+x.id,x.id+' worksheet')
    expect(by('title').textContent===x.title&&by('identifier').textContent.includes(x.pmid),x.id+' fields')
    expect(by('lab').hash==='#'+x.pilot&&by('doc').href.endsWith('/'+x.id+'.md'),x.id+' links')
    expect(by('recent').hidden===!x.update,'supplement '+x.id)
    if(x.update)expect(by('decision').textContent===x.update.lesson&&by('full').href.endsWith('/reading_'+x.id.toLowerCase()+'/README.md'),x.id+' reading')
    if(x.update){
     const root='/reading_'+x.id.toLowerCase()+'/'
     expect(by('newread').href.endsWith(root+x.update.sourceFile)&&by('design').href.endsWith(root+'design.md')&&by('newpolicy').href.endsWith(root+x.update.policyFile),x.id+' review paths')
     by('locations').open=true
     expect(by('where').children.length===x.update.notes.length&&by('where').children.length>0,x.id+' source notes')
     by('refsearch').value='noSuchMention_F40';by('refsearch').dispatchEvent(new Event('input'))
     expect(!by('where').children.length,x.id+' no match')
     by('refsearch').value=x.update.notes[0].url;by('refsearch').dispatchEvent(new Event('input'))
     expect(by('where').children.length>=1,x.id+' matching reference')
     by('refsearch').value='';by('refsearch').dispatchEvent(new Event('input'))
    }
    by('map').open=true
    expect(document.documentElement.scrollWidth<=innerWidth+1,x.id+' overflow')
    for(let a of document.links){if(a.download==='current.bib'&&a.protocol==='data:')continue;expect(a.protocol==='file:',a.href);links.add(a.href.split('#')[0])}
    checked++
   }
   for(let d of ['Article sections','Title or abstract','Record only']){
    by('depth').value=d;filter();numbers.push(by('items').children.length)
   }
   by('depth').value='updates';filter();expect(by('items').children.length===rows.filter(x=>x.update).length,'follow-up filter')
   by('depth').value='';by('find').value='unmatchedXYZ';filter();expect(by('card').hidden,'empty')
   by('find').value='34125071';filter();expect(chosen==='D01'&&by('items').children.length===1,'identifier search')
   by('find').value='';filter();return {checked,links:[...links],numbers}
  })
  assert.deepStrictEqual(test.numbers,[4,45,1]);assert.strictEqual(test.checked,50)
  for(let link of test.links)assert(fs.existsSync(fileURLToPath(link)),link)
  console.log('reader',width,test.checked,'records',test.links.length,'files')
  await page.locator('#find').fill('34125071')
  await page.locator('#items button').first().click()
  await page.screenshot({path:path.join(process.env.CHECK_DIR||'/tmp','private-reader-'+width+'.png')})

  assert.deepStrictEqual(errs,[]);await page.close()
 }
 }finally{await app.close()}
})().catch(e=>{console.error(e.message);process.exitCode=1})
