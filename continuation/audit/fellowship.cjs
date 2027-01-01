const {chromium}=require('playwright'),path=require('path'),assert=require('assert'),{pathToFileURL}=require('url')
;(async()=>{
 const app=await chromium.launch({executablePath:process.env.CHROME_PATH||'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless:true})
 try{
 for(const name of ['01-Brief','02-Change']){
   const p=await app.newPage({viewport:{width:1366,height:888}})
   const errors=[];p.on('pageerror',e=>errors.push(e.message));p.on('request',r=>{if(/^http/.test(r.url()))errors.push('remote request')})
   await p.goto(pathToFileURL(path.resolve(__dirname,'../career/review_panel/case',name+'.html')).href)
   for(const width of [1366,390,360]){
     await p.setViewportSize({width,height:870})
     let overflow=await p.evaluate(()=>document.documentElement.scrollWidth-innerWidth)
     console.log(name,width,'excess',overflow)
     if(overflow>1)errors.push(name+' '+width)
   }
   await p.setViewportSize({width:816,height:1056})
   await p.emulateMedia({media:'print'})
   console.log('Print',name,await p.evaluate(()=>[document.body.getBoundingClientRect().height,document.documentElement.scrollWidth]))
   assert.deepEqual(errors,[]);await p.close()
 }
 }finally{await app.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
