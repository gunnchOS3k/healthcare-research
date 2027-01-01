"use strict";
const path=require("node:path"),os=require("node:os"),assert=require("node:assert/strict");
const {pathToFileURL}=require("node:url");
const runtime=path.join(os.homedir(),".cache","codex-runtimes","codex-primary-runtime","dependencies","node","node_modules");
const {chromium}=require(require.resolve("playwright",{paths:[__dirname,runtime]}));
const executablePath=process.env.CHROME_PATH||"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome";
const file=pathToFileURL(path.join(__dirname,"results","scorecard.html")).href;
(async()=>{
 const app=await chromium.launch({executablePath,headless:true,args:["--disable-background-networking"]});
 try {
  console.log("Chrome",app.version());
  for(const width of [1366,390,320]){
   const tab=await app.newPage({viewport:{width,height:810},offline:true,isMobile:width<500,serviceWorkers:"block"});
   const errors=[];
   tab.on("pageerror",x=>errors.push(x.message));
   tab.on("request",r=>{if(r.url()!==file)errors.push(r.url())});
   await tab.goto(file);
   const actual=await tab.locator("tbody td").allTextContents();
   assert.deepEqual(actual,["84","73.68%","21.00%","90","78.95%","20.95%","37","32.46%","21.00%"]);
   assert.equal(await tab.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),true);
   assert.equal(await tab.locator("script").count(),0);
   assert.match(await tab.innerText("main"),/−0.13 to −0.01/);
   assert.deepEqual(errors,[]);
   console.log(width,"px | offline, dimensions, summary cells and contrast OK");
   await tab.close();
  }
 }finally{await app.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
