const {chromium}=require('playwright'), assert=require('node:assert/strict');
const {pathToFileURL}=require('node:url');
(async()=>{
const b=await chromium.launch({channel:'chrome',headless:true});
try{
 for(const width of [320,1200]){
  const p=await b.newPage({viewport:{width,height:840},offline:true});
  await p.goto(pathToFileURL(__dirname+'/practice.html').href);
  const press=async s=>{for(let k of s.split(' ')) await p.keyboard.press(k)};
  const focus=async id=>assert.equal(await p.evaluate(()=>document.activeElement.id),id);
  await press('Tab Enter');await focus('time');
  await press('Tab Tab Tab Enter');await focus('time');
  assert.match(await p.locator('#status').textContent(),/before reviewing/);
  await press('t Tab Tab Enter');await focus('time');
  assert.equal(await p.locator('#time').inputValue(),'Thursday 14:00');
  await press('Tab Space Tab Enter');await focus('time');
  assert.equal(await p.locator('#time').inputValue(),'');
  await press('t Tab Tab Tab Enter');await focus('back');
  await press('Enter');await focus('time');
  await press('Tab Tab Tab Enter Tab Enter');await focus('reset');
  assert.match(await p.locator('#status').textContent(),/Nothing booked/);
  await press('Enter');await focus('start');
  for(let v of ['es','ar','en']){
   await p.locator('#lang').selectOption(v);
   assert.equal(await p.locator('li').count(),5);
   assert.equal(await p.locator('#steps').getAttribute('lang'),v);
   assert.ok(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
  }
  console.log('Passed',width,'keyboard, invalid entry, recovery, back, reset and three label lists');
  await p.close();
 }
}finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
