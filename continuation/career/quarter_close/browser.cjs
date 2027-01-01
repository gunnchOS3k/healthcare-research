"use strict";
const path=require("node:path"), fs=require("node:fs"), os=require("node:os");
const assert=require("node:assert/strict"), {pathToFileURL}=require("node:url");
const runtime=path.join(os.homedir(),".cache","codex-runtimes","codex-primary-runtime","dependencies","node","node_modules");
const {chromium}=require(require.resolve("playwright",{paths:[__dirname,runtime]}));
const app=process.env.CHROME_PATH||"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome";
const target=pathToFileURL(path.join(__dirname,"index.html")).href;
const original=[
  ["70,000","57,000","1800","0","1200","funds"],
  ["86300","39,600","0","2800","4100","review"],
  ["100600","24400","2100","0","2900","forward"],
  ["117000","11800","0","0","1200","funds"]
];
const fields=["posted","open","pending","gap","headroom"];
const names={funds:"Hold for funding",review:"Hold for controller",forward:"Forward for a separate"};
const dollars=n=>"$"+Number(n).toLocaleString("en-US");
(async()=>{
  const browser=await chromium.launch({executablePath:app,headless:true,
    args:["--disable-background-networking","--disable-component-update"]});
  try {
    console.log("Chrome",browser.version());
    for(const width of [1366,390,320]){
      const errors=[];
      const page=await browser.newPage({viewport:{width,height:810},offline:true,
        serviceWorkers:"block",isMobile:width<500,hasTouch:width<500});
      page.setDefaultTimeout(3500);
      page.on("pageerror",e=>errors.push(String(e)));
      page.on("console",e=>{if(e.type()==="error")errors.push(e.text())});
      page.on("request",r=>{if(r.url()!==target)errors.push(r.url())});
      const ui=s=>page.locator("#"+s), press=key=>page.keyboard.press(key);
      await page.goto(target);
      if(errors.length)throw Error(JSON.stringify(errors));
      const layout=async()=>{
        const problems=await page.evaluate(()=>{
          const issue=[];
          if(document.documentElement.scrollWidth>window.innerWidth+1)issue.push("Overflow");
          if(/undefined|NaN/.test(document.body.innerText))issue.push("Broken value");
          if(document.querySelector(".bar").getBoundingClientRect().top<0)issue.push("Privacy label");
          for(const x of document.querySelectorAll("input,button,summary")){
            const b=x.getBoundingClientRect();
            if(!b.width)continue;
            if(b.left<0||b.right>innerWidth+1)issue.push(x.id+" bounds");
            if(!x.labels?.length&&!x.innerText.trim())issue.push(x.id+" label");
          }
          return issue;
        });
        assert.deepEqual(problems,[],String(width)+" px layout");
      };
      const screenshot=async(label)=>{
        if(process.argv.includes("--inspect"))await page.screenshot({
          path:path.join(__dirname,"review-"+width+"-"+label+".png"),fullPage:false});
      };
      const choose=value=>page.locator('input[value="'+value+'"]').check();
      const fill=async values=>{
        for(const [i,k] of fields.entries())await ui(k).fill(values[i]);
        await choose(values[5]);
      };
      assert(await ui("app").isVisible());
      assert(await ui("step1").isDisabled());
      assert(await ui("review").isHidden());
      assert.equal(await ui("events").locator("li").count(),6);
      await layout();
      await screenshot("start");
      await press("Tab");
      assert.equal(await page.evaluate(()=>document.activeElement.textContent),"Skip to report");
      await press("Enter");
      assert(await ui("report").evaluate(e=>e===document.activeElement));
      await ui("check").click();
      assert(await ui("problem").isVisible());
      assert(await ui("posted").evaluate(e=>e===document.activeElement));
      for(const bad of ["-10","2.5","1e4","52,0","130001","$","<img>"]){
        await ui("posted").fill(bad);
        await ui("check").click();
        assert(await ui("step1").isDisabled());
        assert(await ui("copy").isDisabled());
        assert(await ui("review").isHidden());
      }
      for(const [i,k] of fields.entries())await ui(k).fill(original[0][i]);
      await ui("check").click();
      assert.match(await ui("problem").innerText(),/Choose one/);
      await press("Space");
      await ui("headroom").fill("3000");
      await ui("check").focus();
      await press("Enter");
      assert.match(await ui("feedback").innerText(),/Reconsider/);
      assert(await ui("feedback").evaluate(e=>e===document.activeElement));
      assert.match(await ui("history").innerText(),/\$3,000/);
      assert.match(await ui("corrections").innerText(),/4 of 5/);
      await ui("retry").click();
      assert.equal(await ui("posted").inputValue(),"");
      assert(await ui("posted").evaluate(e=>e===document.activeElement));
      for(let i=0;i<4;i++){
        const row=original[i];
        const period=[71,81,90,90][i], received=[71,81,90,96][i];
        assert.equal(await ui("period").innerText(),"Day "+period);
        assert.equal(await ui("known").innerText(),"Day "+received);
        assert.equal(await ui("events").locator("li").count(),[6,5,4,3][i]);
        assert.equal(await ui("table").locator("tbody tr").count(),4);
        assert.equal(await ui("cards").locator(".account").count(),4);
        if(i<3)assert.doesNotMatch(await page.locator("body").innerText(),/E04|E05|B04/);
        if(i>0)assert(await ui("review").isHidden());
        await page.locator("#reference summary").click();
        assert.equal(await ui("quick").locator("p").count(),5);
        assert((await ui("quick").innerText()).includes(i<2?"$28,800":"$32,700"));
        await layout();
        await fill(row);
        await ui("headroom").fill("0");
        await ui("copy").click();
        assert.equal(await ui("headroom").inputValue(),row[4]);
        await ui("check").click();
        assert.match(await ui("corrections").innerText(),/5 of 5/);
        assert.match(await ui("feedback").innerText(),/Recommendation matches/);
        assert((await ui("verdict").innerText()).startsWith(names[row[5]]));
        if(i===0)assert.match(await ui("history").innerText(),/\$3,000/);
        await layout();
        if(i===3)await screenshot("answers");
        for(const bad of ["","0","-1","1.5","1e2","130001","2,50","$-9"]){
          await ui("size").fill(bad);
          assert(await ui("sizeError").isVisible());
          assert.equal(await ui("compare").innerText(),"");
        }
        for(const id of ["limit","over","original"]){
          await ui(id).click();
          assert(await ui("sizeError").isHidden());
          const amount=id==="limit"?+row[4]:id==="over"?+row[4]+1:2500;
          assert.equal(await ui("size").inputValue(),String(amount));
          const expected=i===1?"review":amount>+row[4]?"funds":"forward";
          assert((await ui("compare").innerText()).startsWith(names[expected]));
        }
        for(const amount of [1,1199,1200,1201,2499,2500,2501,2899,2900,2901,4100,4101,130000]){
          await ui("size").fill(dollars(amount));
          const trial=await ui("compare").innerText();
          const expected=i===1?"review":amount>+row[4]?"funds":"forward";
          assert(trial.startsWith(names[expected]));
          assert(trial.includes(dollars(Math.abs(+row[4]-amount))));
        }
        await ui("next").focus();
        await press("Enter");
        if(i<3)assert(await ui("report").evaluate(e=>e===document.activeElement));
      }
      assert(await ui("summary").evaluate(e=>e===document.activeElement));
      assert.match(await ui("defense").innerText(),/\$400.*\$1,300/);
      assert.equal(await ui("choices").locator("section").count(),4);
      assert.match(await ui("choices").innerText(),/\$3,000/);
      await layout();
      await ui("step0").click();
      assert(await ui("recap").isHidden());
      assert.match(await ui("history").innerText(),/\$3,000/);
      assert.equal(await ui("size").inputValue(),"$130,000");
      await ui("restart").click();
      await ui("keep").click();
      assert(await ui("review").isVisible());
      await ui("restart").click();
      await ui("clear").click();
      assert(await ui("review").isHidden());
      assert(await ui("step1").isDisabled());
      await fill(original[0]);await ui("check").click();
      await page.reload();
      assert(await ui("review").isHidden());
      assert.equal(await ui("posted").inputValue(),"");
      assert(await ui("step1").isDisabled());
      assert.equal(await page.evaluate(()=>localStorage.length+sessionStorage.length),0);
      for(const intermediate of [651,960,961,1080,1081]){
        await page.setViewportSize({width:intermediate,height:810});
        await layout();
      }
      assert.deepEqual(errors,[]);
      await page.close();
      console.log(width,"px | four reports, retry, 52 manual prices, 12 presets, guards, keyboard, reset, offline OK");
    }
  }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
