const {chromium}=require('playwright'),fs=require('node:fs'),path=require('node:path')
const assert=require('node:assert'),{fileURLToPath,pathToFileURL}=require('node:url')
;(async()=>{
const b=await chromium.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless:true})
try{
 const base=pathToFileURL(path.join(__dirname,'index.html')).href
 const errs=[]
 const p=await b.newPage({acceptDownloads:true})
 p.on('pageerror',e=>errs.push(e.message))
 await p.route('**/*',r=>{if(r.request().url().startsWith('file:'))return r.continue();errs.push('remote');return r.abort()})
 for(const width of [1366,390,320]){
  await p.setViewportSize({width,height:920})
  await p.goto(base+'#G20')
  assert((await p.locator('#label').textContent()).startsWith('G20'))
  const paths=await p.evaluate(()=>{
   const files=new Set()
   const assert=(x,s)=>{if(!x)throw Error(s)}
   const check=()=>assert(document.documentElement.scrollWidth<=innerWidth+1,'overflow')
   assert(sheets.length===50,'quantity')
   for(const r of sheets){
    document.querySelector('[data-id="'+r.candidate+'"]').click()
    assert(el('body').querySelectorAll('section').length===5,'sections')
    assert(el('body').querySelectorAll('h3').length===r.projects.split('|').length,'project count')
    assert(el('body').textContent.includes('G15 remains unauthorized.'),'release')
    assert(el('blank').href.endsWith(r.encoded),'file')
    assert(el('body').querySelector('a').hash==='#'+r.neighbor,'neighbor')
    for(const a of document.links)if(a.protocol==='file:')files.add(a.href.split('#')[0])
    check()
   }
   for(const [k,n] of [['no_text',32],['standalone',17],['component_only',1]]){
    el('history').value=k;el('history').dispatchEvent(new Event('change'))
    assert(el('list').children.length===n,'classification')
   }
   el('clear').click()
   for(const [key,n] of [['a02',1],['HA-01',4],['no such name wxyz',0]]){
    el('query').value=key;el('query').dispatchEvent(new Event('input'))
    assert(el('list').children.length===n,'search '+key+' '+el('list').children.length)
    assert(el('record').hidden===(n===0),'empty')
   }
   el('clear').click();show('A02');check()
   return [...files]
  })
  for(const f of paths)assert(fs.existsSync(fileURLToPath(f)),f)
  await p.evaluate(()=>window.scrollTo(0,0))
  await p.screenshot({path:path.join(process.env.CHECK_DIR,'forms-'+width+'.png')})
  await p.locator('#body a').first().click()
  await p.waitForFunction(()=>document.querySelector('#label').textContent.startsWith('A01'))
  const [d]=await Promise.all([p.waitForEvent('download'),p.locator('#blank').click()])
  assert(fs.readFileSync(await d.path()).equals(fs.readFileSync(path.join(__dirname,'forms/A01.md'))))
  await p.emulateMedia({media:'print'})
  assert(!await p.locator('aside').isVisible())
  assert(!await p.locator('nav').isVisible())
  await p.emulateMedia({media:'screen'})
  console.log(width,paths.length,'local destinations, 50 records, filters, links, print mode and download')
 }
 assert.deepEqual(errs,[])
}finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
