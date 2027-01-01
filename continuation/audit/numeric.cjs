const {chromium}=require('playwright'),path=require('path'),fs=require('fs'),assert=require('assert'),{pathToFileURL,fileURLToPath}=require('url')
;(async()=>{
 const root=path.resolve(__dirname,'../review/numeric_review')
 const app=await chromium.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless:true})
 try{
 const page=await app.newPage({acceptDownloads:true})
 let errs=[];page.on('pageerror',e=>errs.push(e.message));page.on('request',r=>{if(!r.url().startsWith('file:'))errs.push('unexpected '+r.url())})
 await page.goto(pathToFileURL(path.join(root,'index.html')).href+'#QI01-13')
 assert((await page.locator('h2').innerText()).includes('QI01'))
 for(let width of [1366,390,320]){
  await page.setViewportSize({width,height:870})
  let out=await page.evaluate(width=>{
    let paths=new Set(),count=0,refs=0
    let check=()=>{if(document.documentElement.scrollWidth>width+1)throw Error('overflow '+width+' '+detail.querySelector('h2').innerText)}
    for(let x of data){
      select(x)
      check()
      if(detail.querySelectorAll('section').length!==x.detail.length+x.prior.length)throw Error('missing detail')
      for(let a of document.links)paths.add(a.href)
      let terms=detail.querySelectorAll('.expression')
      if(terms.length!==(x.extra?.spans.length||0))throw Error('missing spans')
      if(x.extra&&!detail.textContent.includes(x.extra.spans[0].text))throw Error('wrong field')
      if(!x.detail.length&&!x.prior.length&&!x.extra)throw Error('unlinked line')
      if(x.r.inventory===193&&!detail.textContent.includes('2025-05-22 electronic'))throw Error('date exception')
      if(x.r.category==='references'){
       if(!x.refs.length||!detail.textContent.includes(x.refs[0].id))throw Error('source display')
       refs+=x.refs.length
      }
      count++
    }
    if(refs!==57)throw Error('sources')
    for(let [k,n] of [['flag',4],['open',88],['table',131],['ref',56],['coverage',133],['meaning',2]]){filter.value=k;render();if(list.children.length!==n)throw Error(k+' '+list.children.length)}
    by('filters').reset();query.value='impossiblexxx';render();if(list.children.length)throw Error('empty')
    for(let b of document.querySelectorAll('[data-pick]')){b.click();check();if(!detail.querySelector('aside'))throw Error('selection')}
    return [count,[...paths]]
  },width)
  assert(out[0]===490)
  for(let p of out[1])assert(fs.existsSync(fileURLToPath(p)),p)
  console.log(width,out[0],out[1].length)
 }
 for(let a of await page.locator('[download]').all()){
  let [d]=await Promise.all([page.waitForEvent('download'),a.click()])
  assert(fs.readFileSync(await d.path()).equals(fs.readFileSync(path.join(root,d.suggestedFilename()))))
 }
 assert.deepStrictEqual(errs,[]);console.log('4 downloads match. No external traffic or errors.')
 }finally{await app.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
