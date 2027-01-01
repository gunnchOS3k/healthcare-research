// Load independent expectations from the written lesson, answer and CSV.
// Interact with printed labels and DOM elements. No application variables or APIs.
const { chromium } = require('playwright');
const { execFileSync } = require('node:child_process');
const path = require('node:path');
const { pathToFileURL } = require('node:url');

const source = path.resolve(__dirname, '../../labs/index.html');
const observe = process.argv.includes('--observe');
const tasks = JSON.parse(execFileSync(process.env.PYTHON || 'python3',
    ['-B', path.join(__dirname, 'written.py')], {encoding:'utf8'}));

// Evaluated inside Chrome, one case at a time. A guide can contain centered
// dots inside a control value. Match full option labels without tokenizing.
function student(t) {
  const el = id => document.getElementById(id);
  const verify = (ok, label) => { if (!ok) throw Error(t.id + ' ' + label); };
  const read = id => el(id).innerText;
  const state = {id:t.id, kind:t.kind, physicalLines:t.lines, field:t.measure,
                 answer:t.answer, responses:0, codes:0, flags:[]};
  function tab(label) {
    const btn = [...el('tabs').querySelectorAll('button')].find(x=>x.textContent===label);
    verify(btn && !btn.disabled,'missing tab '+label);
    btn.click();
  }
  function answer(text, mode) {
    if (!el('reading').open) el('reading').querySelector('summary').click();
    const input=el('guess');
    verify(input.getClientRects().length && !input.disabled, 'answer box inaccessible');
    input.value=text;
    input.dispatchEvent(new Event('input',{bubbles:true}));
    if (mode==='keyboard') input.dispatchEvent(new KeyboardEvent('keydown',{key:'Enter',bubbles:true}));
    else el('check').click();
    const result=read('hint');
    verify(result.trim(), 'feedback not visible');
    state.responses++;
    const accepted = /^(The difference|The category) matches\./.test(result);
    if (mode==='correct' || mode==='keyboard') verify(accepted,'rejected '+JSON.stringify(text)+' '+result);
    if (mode==='reject') verify(!accepted,'accepted '+JSON.stringify(text));
    if (mode==='reverse') verify(!accepted && /sign/i.test(result),'missed reversal '+result);
    if (mode==='empty') verify(!accepted && /enter a response/i.test(result),'empty '+result);
    return accepted;
  }
  const controls = () => [...el('controls').querySelectorAll('select')];
  function select(knobs) {
    verify(controls().length===knobs.length,'control count');
    controls().forEach((select,i)=>{
      verify(select.getClientRects().length && !select.disabled,'disabled control');
      const candidates=[...select.options].filter(opt=>opt.text===knobs[i]);
      verify(candidates.length===1 && !candidates[0].disabled,'control '+knobs[i]);
      select.selectedIndex=candidates[0].index;
      select.dispatchEvent(new Event('change',{bubbles:true}));
    });
    verify(!read('alert'),'missing case '+read('alert'));
  }
  function value(label) {
    const cells=[...el('values').querySelectorAll('div')].filter(x=>
      x.querySelector('small')?.textContent===label);
    verify(cells.length===1,'measure '+label);
    return cells[0].querySelector('strong').textContent;
  }
  function verifySelection(i) {
    controls().forEach((s,j)=>{
      verify(s.selectedOptions[0]?.text === t.selectors[i][j][1],'unexpected label at '+j);
    });
    const v=value(t.field);
    verify(t.display[i]===v,'reading '+v+' expected '+t.display[i]);
    if (i===1) {
      verify(read('caption').startsWith('Pinned'), 'first case no longer pinned');
      for (const [key,v] of t.selectors[0]) verify(read('caption').includes(key+' '+v),'lost '+key);
    }
  }

  const button = el('list').querySelector('button[data-id="'+t.id+'"]');
  verify(button && !button.disabled,'absent project');
  button.click();
  tab('Seven stages');
  const lesson=read('prose');
  const labels=t.selectors.map(group=>group.map(([key,v])=>key+' = '+v).join(' · '));
  verify(lesson.includes('Select '+labels[0]+'. Choose Keep for comparison.'),'first instruction');
  verify(lesson.includes('Select '+labels[1]+'. Read the labels as printed'),'second instruction');
  verify(lesson.includes('lines '+t.lines[0]+' and '+t.lines[1]),'lesson locators');
  tab('Experiment');
  verify(el('csv').href.endsWith('/'+t.id+'/comparison.csv'),'settings link');
  t.selectors.forEach((expected,i)=>{
    const fields=controls();
    expected.forEach(([name],j)=>verify(fields[j].parentElement.firstChild.textContent===name,
                                          'control name '+name));
    select(expected.map(x=>x[1]));
    verifySelection(i);
    if(!i) el('pin').click();
  });
  // The manually selected pair should work without using the shortcut buttons.
  answer(t.answer,'correct');
  select(t.selectors[0].map(x=>x[1]));
  if (/^(The difference|The category) matches\./.test(read('hint')))
    state.flags.push('stale success after changing a setting');
  // Check the same visible steps against the printed key and board, then
  // independently navigate back to the pair with the two tutor buttons.
  tab('Answer key');
  verify(read('prose').includes(t.printed), 'printed key not presented');
  tab('Board brief');
  verify(read('prose').includes(t.evidence), 'printed board evidence');
  tab('Experiment');
  el('reset').click();
  if (!el('reading').open) el('reading').querySelector('summary').click();
  verify(read('task').includes(t.field),'quiz asks for different field');
  el('tryB').click();
  verify(read('hint').includes('Pin row '+t.lines[0]), 'second step before first needs guidance');
  answer(t.answer,'reject');
  verify(read('hint').includes('Pin row '+t.lines[0]), 'asked for a grade without an anchor');
  // Now complete step 1, attempt to grade it alone, then complete step 2.
  for (const [i,id] of ['tryA','tryB'].entries()) {
    verify(read(id).endsWith('row '+t.lines[i]),'step row disagrees with lesson');
    el(id).click();
    verifySelection(i);
    if(i===0){
      answer(t.answer,'reject');
      verify(read('hint').includes('Show row '+t.lines[1]), 'first-only feedback');
    }
  }

  answer('','empty');
  answer('   ','empty');
  answer(t.reverse,t.kind==='number'?'reverse':'reject');
  answer(t.answer,'correct');
  if (t.kind==='number') {
    answer(t.visible_difference,'correct');
    answer(t.rounded,'correct');
    answer(t.answer.replace('-', '−'),'correct');
    answer('0','reject');
    answer('NaN','reject');
    answer('1e900','reject');
    answer(String(Number(t.answer)+0.00001),'reject');
    state.displayAffected=Number(t.visible_difference)!==Number(t.answer);
  } else {
    answer(' '+t.answer.toUpperCase()+' ','correct');
    answer('0','reject');
    if(t.id==='GH-05') answer('6.3333','reject');
  }
  // Do not mistake feedback about a preassigned answer for proof that
  // the learner actually selected the requested cases in the right order.
  {
    el('reset').click();
    el('invalid').click();
    verify(read('alert') && !el('values').children.length, 'expected no reading');
    if (answer(t.answer,'observe')) state.flags.push('fixed answer still graded on missing input');
    else verify(read('hint').includes('No reading'), 'missing input feedback');
    el('reset').click();
    select(t.selectors[1].map(x=>x[1]));
    el('pin').click();
    select(t.selectors[0].map(x=>x[1]));
    if (answer(t.answer,'observe')) state.flags.push('fixed answer still graded on reversed selection');
    else verify(read('hint').includes('Pin row '+t.lines[0]), 'reversed input feedback');
    el('tryA').click();
    el('tryB').click();
    answer(t.answer,'keyboard');
    el('guess').value='';
    el('guess').dispatchEvent(new Event('input',{bubbles:true}));
    verify(!read('hint'), 'stale result while editing');
  }
  for(const probe of t.probes) {
    select(probe.knobs);
    const actual=value(probe.field.replaceAll('_',' '));
    verify(actual===probe.value, 'status line '+probe.line+' '+probe.field+' '+actual+' vs '+probe.value);
    state.codes++;
  }
  return state;
}

async function main(){
  const browser=await chromium.launch({
    executablePath:process.env.CHROME_PATH||'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
    headless:true, args:['--disable-background-networking','--no-first-run','--disable-sync']
  });
  const forbidden=[], errors=[], solved=[];
  try{
    const context=await browser.newContext({offline:true, serviceWorkers:'block',
       acceptDownloads:false, viewport:{width:1366,height:860}});
    await context.route('**/*', route=>{
      const url=route.request().url();
      if (url.startsWith('file:')) return route.continue();
      forbidden.push(new URL(url).protocol);
      return route.abort();
    });
    const page=await context.newPage();
    page.on('pageerror',e=>errors.push(e.message));
    page.on('request',req=>{if (!req.url().startsWith('file:')) forbidden.push(new URL(req.url()).protocol)});
    await page.goto(pathToFileURL(source).href);
    await page.waitForSelector('#controls select',{timeout:6000});
    for (const task of tasks) {
      try { solved.push(await page.evaluate(student, task)) }
      catch(e){errors.push(e.message.split('\n')[0])}
    }
    const report={chrome:browser.version(), expected:tasks.length, checked:solved.length,
      arithmetic:solved.filter(r=>r.kind==='number').length, category:solved.filter(r=>r.kind==='label').length,
      responses:solved.reduce((a,r)=>a+r.responses,0), codes:solved.reduce((a,r)=>a+r.codes,0),
      roundedInputsDiffer:solved.filter(r=>r.displayAffected).map(r=>r.id),
      observations:[...new Set(solved.flatMap(r=>r.flags))].map(note=>({note,
        count:solved.filter(r=>r.flags.includes(note)).length,
        examples:solved.filter(r=>r.flags.includes(note)).map(r=>r.id).slice(0,3)})),
      forbidden, errors};
    console.log(JSON.stringify(report,null,2));
    if(errors.length||forbidden.length||solved.length!==120 || (!observe && report.observations.length))
      process.exitCode=1;
  }finally{await browser.close()}
}
main().catch(e=>{console.error(e.message);process.exitCode=1});
