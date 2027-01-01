const {chromium}=require('playwright');
const {pathToFileURL}=require('node:url');
const {readFileSync}=require('node:fs');
const assert=require('node:assert/strict');
function rows(key){
 const [head,...body]=readFileSync(__dirname+'/results/'+key+'.csv','utf8').trim().split('\n');
 return body.map(r=>Object.fromEntries(r.split(',').map((x,i)=>[head.split(',')[i],x])));
}
(async()=>{
 const b=await chromium.launch({channel:'chrome',headless:true});
 console.log('Headless Chrome',b.version());
 try{
  for(const [width,font] of [[1200,1],[320,1],[320,2]]){
   const p=await b.newPage({viewport:{width,height:850},offline:true});
   const errors=[];
   p.on('pageerror',e=>errors.push(e.message));
   p.on('request',r=>{if(!r.url().startsWith('file:'))errors.push('nonlocal request')});
   await p.goto(pathToFileURL(__dirname+'/results/choice.html').href);
   await p.evaluate(n=>document.documentElement.style.fontSize=n*100+'%',font);
   const disabled=async id=>assert.equal(await p.locator('#'+id).isDisabled(),true,id);
   const keys=async list=>{for(const k of list.split(' '))await p.keyboard.press(k)};
   const state=async pattern=>assert.match(await p.locator('#state').textContent(),pattern);
   const summary=async expected=>assert.deepEqual(await p.locator('#summary strong').allTextContents(),expected);
   await state(/No choice selected/);await disabled('queue');await disabled('withdraw');await disabled('send');await disabled('use');
   assert.equal(await p.getByRole('button',{name:'Allow',exact:true}).count(),1);
   assert.equal(await p.getByRole('button',{name:'Decline',exact:true}).count(),1);
   await keys('Tab Tab Enter');await state(/Declined/);await disabled('queue');
   await keys('Shift+Tab Enter Tab Tab Tab Enter Enter');await summary(['Sent','1','0']);
   await keys('Shift+Tab Enter');await state(/Withdrawn/);await summary(['Stopped','1','1']);await disabled('use');
   await keys('Enter');await state(/Allowed/);await summary(['Stopped','1','1']);await disabled('use');
   await keys('Tab Tab Tab Enter Enter Enter');await summary(['Used','2','1']);
   await keys('Enter');await summary(['Used','2','2']);
   await keys('Tab Tab Enter');await summary(['Used','2','0']);await disabled('ack');
   await keys('Enter');await state(/No choice selected/);await summary(['None','0','0']);
   const n=await p.evaluate(({jobs,groups})=>{
    const $=k=>document.getElementById(k);
    let checks=0;
    for(const group of groups)for(const job of jobs){
     if(job.send_lag!==group.send_lag||job.use_lag!==group.use_lag||job.policy!==group.policy)continue;
     $('job').value=job.job;$('sendLag').value=job.send_lag;$('useLag').value=job.use_lag;$('ackLag').value=group.ack_lag;
     $('job').dispatchEvent(new Event('change'));
     const card=$('comparison').children[group.policy==='current'?0:1];
     const expect=(job.send==='1'?'Sent':'Send blocked')+' · '+(job.use==='1'?'Used':'Use blocked');
     if(card.children[1].textContent!==expect||card.children[3].textContent!=='All jobs · '+group.pending_at_30+' pending at minute 30')throw Error('incorrect result');
     if(document.documentElement.scrollWidth>innerWidth)throw Error('horizontal overflow');
     checks++;
    }
    return checks;
   },{jobs:rows('jobs'),groups:rows('recipient_summary')});
   assert.equal(n,720);
   await p.reload();await state(/No choice selected/);await summary(['None','0','0']);
   assert.deepEqual(errors,[]);
   console.log('Width',width,'text multiplier',font,'keyboard, decline, withdrawal, renewed choice, copy acknowledgment, reset, reload and 720 fixed cards passed. No nonlocal request.');
   await p.close();
  }
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
