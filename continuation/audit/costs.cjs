const {chromium}=require('playwright'), path=require('path'),fs=require('fs'),assert=require('assert'),{pathToFileURL}=require('url')
;(async()=>{
 let root=path.resolve(__dirname,'../review/continuity_costs')
 const app=await chromium.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless:true})
 try{
 const page=await app.newPage({acceptDownloads:true})
 let errs=[];page.on('pageerror',e=>errs.push(e.message));page.on('request',r=>{if(!r.url().startsWith('file:'))errs.push('unexpected '+r.url())})
 await page.goto(pathToFileURL(path.join(root,'dashboard.html')).href)
 for(let width of [1366,390,320]){
  await page.setViewportSize({width,height:800})
  for(let code of ['EX-02','EX-05','FS-03','FS-04']){
   await page.selectOption('#decision',code)
   const file=path.join(root,'results',code+'.csv')
   const [head,...rows]=fs.readFileSync(file,'utf8').trim().split(/\r?\n/).map(r=>r.split(','))
   let n=await page.evaluate(({rows,head,width})=>{
     const controls=[...document.querySelectorAll('#controls select')]
     const read=()=>[...document.querySelectorAll('#totals strong')].map(e=>e.textContent)
     let start=read().join()
     for(let r of rows){
       controls.forEach((s,j)=>s.value=r[j])
       controls.at(-1).dispatchEvent(new Event('change'))
       let got=read(),needed=[...document.querySelectorAll('#totals div')].map(e=>r[head.indexOf(e.firstChild.data.replaceAll(' ','_'))])
       if(!got.length||got.join()!=needed.join()||document.documentElement.scrollWidth>width+1)throw Error(JSON.stringify({r,got,needed,width}))
       for(let b of document.querySelectorAll('.bar'))if(b.getBoundingClientRect().width>b.parentNode.clientWidth+1)throw Error('scale overflow')
     }
     controls[0].value='invalid';controls[0].dispatchEvent(new Event('change'))
     if(read().length||!document.querySelector('#totals').textContent.includes('unavailable'))throw Error('state')
     document.querySelector('#reset').click();if(read().join()!==start)throw Error('reset')
     return rows.length
   },{rows,head,width})
   let [d]=await Promise.all([page.waitForEvent('download'),page.locator('#csv').click()])
   assert(fs.readFileSync(await d.path()).equals(fs.readFileSync(file)))
   console.log(code,n,width)
  }
 }
 assert.deepStrictEqual(errs,[])
 }finally{await app.close()}
})()
