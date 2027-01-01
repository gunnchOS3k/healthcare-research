// Run from this folder via workbook.py. Author and re-open using the bundled spreadsheet engine.
import {FileBlob, SpreadsheetFile, Workbook} from '@oai/artifact-tool';
import fs from 'node:fs/promises';
import assert from 'node:assert/strict';
import path from 'node:path';
const [mode,target,preview]=process.argv.slice(2);
const src='../../../projects/VC-01/';
const range=(s,a)=>s.getRange(a), cell=(s,a)=>range(s,a).values[0][0];
const val=(s,a,v)=>{range(s,a).values=[[v]]};
const set=(s,a,v)=>{range(s,a).formulas=[['='+v]]};
const cf=(s,a,f)=>{range(s,a).conditionalFormats.addCustom(f,{fill:'#FFE3DF',font:{bold:true,color:'#9A2015'}})};
const format=(s,a,f)=>range(s,a).setNumberFormat(f);
const style=(s,a)=>range(s,a).format;
const face='Helvetica Neue', navy='#233B50', blue='#336B87', green='#00753C', ink='#000000';
const usd='"$"#,##0.00;("$"#,##0.00);"-"', plain='#,##0.00;(#,##0.00);"-"', pct='0.0%;(0.0%);0.0%';
const cols='CDEFGHIJKLMNOPQR'.split('');
const matrix=async(name,a)=>{
 const book=await Workbook.fromCSV(await fs.readFile(src+name,'utf8'),{sheetName:'Input'});
 return book.worksheets.getItemAt(0).getRange(a).values;
};
const months=(await matrix('months.csv','A2:E13')).map((r,i)=>r.map((x,k)=>{
 assert(x!==null && x!=='' && Number.isInteger(+x));if(!k)assert.equal(+x,i+1);return +x;
}));
const control=(await matrix('starter.csv','S2:V2'))[0].map(Number);
assert.deepEqual(control,[3,50,100,30000]);
function init(s,title,widths,n,color){
 const end=String.fromCharCode(65+widths.length);
 s.showGridLines=false;s.tabColor=color;
 const whole=style(s,'A2:'+end+n);whole.verticalAlignment='center';whole.rowHeight=14;
 whole.font={name:face,size:10,color:ink};whole.horizontalAlignment='right';
 style(s,'A2').columnWidth=2.83203125;
 widths.forEach((w,i)=>style(s,String.fromCharCode(66+i)+'2').columnWidth=w);
 const b=style(s,'B2:B'+n);b.horizontalAlignment='left';
 val(s,'B2',title);val(s,'B3',s.name);
 const t=style(s,'B2:'+end+'2');t.rowHeight=21;t.font={name:face,size:14,bold:true,color:navy};
 t.horizontalAlignment='left'; t.borders={bottom:{style:'thin',color:'#A3BDCE'}};
 style(s,'B3').font.color=blue;
}
function band(s,addr,title,gap=false){
 const a=addr.split(':')[0], n=Number(a.substring(1));
 val(s,a,title);val(s,'A'+n,'x');style(s,'A'+n).font.color='#C3D0D8';
 const f=style(s,addr);f.fill='#E0ECF3';f.font.bold=true;f.font.color=navy;f.horizontalAlignment='left';
 f.borders={preset:'outside',style:'thin',color:'#CDDDE6'};
 if(gap)style(s,'B'+(n+1)).rowHeight=6;
}
function header(s,a,row){
 if(row)range(s,a).values=[row];
 const f=style(s,a);f.fill='#F2F2F2';f.horizontalAlignment='center';f.font.bold=true;f.font.color=navy;
}
function note(s,a,v){val(s,a,v);const f=style(s,a);f.font.italic=true;f.font.color=navy;f.horizontalAlignment='left'}
function sumrow(s,a){const f=style(s,a);f.font.bold=true;f.borders={top:{style:'thin',color:'#99B7C8'}}}
function labels(s,a,v){range(s,a).values=v.map(x=>[x]);style(s,a).horizontalAlignment='left'}
function link(s,a,v){set(s,a,v);style(s,a).font.color=green}
function makeTerms(s){
 init(s,'VC-01 payment terms and service volume',[27,16,17,15,27,16],35,'#CFAF81');
 band(s,'B5:D5','Terms you can change',true);band(s,'F5:G5','Fixed contract terms');
 header(s,'B7:D7',['Input','Value','Review']);header(s,'F7:G7',['Payment or cost','Value']);
 labels(s,'B8:B11',['Linked lag in months','Share of difference','Outside spending scale','Opening cash']);
 labels(s,'C8:C11',control);const inputs=style(s,'C8:C11');inputs.horizontalAlignment='right';inputs.fill='#FFE599';inputs.font.color='#0000FF';
 format(s,'C8','0');format(s,'C9:C10','0"%"');format(s,'C11',usd);
 const options=[[0,1,3],[0,50,100],[80,100,120]];
 options.forEach((vals,i)=>{
  const a='C'+(8+i);
  range(s,a).dataValidation={rule:{type:'list',values:vals.map(String)}};
  set(s,'D'+(8+i),'IF(COUNT('+a+')=0,"Input needed",IF(OR('+vals.map(x=>a+'='+x).join(',')+'),"Valid","Check value"))');
 });
 s.dataValidations.add({range:'C11',rule:{type:'whole',operator:'greaterThanOrEqual',formula1:0}});
 set(s,'D11','IF(COUNT(C11)=0,"Input needed",IF(OR(C11<0,INT(C11)<>C11),"Check value","Valid"))');
 cf(s,'C8:D11','$D8<>"Valid"');
 labels(s,'F8:F16',['Fee per visit','Base per member','Benchmark per member','Process cutoff','At or above cutoff','Below cutoff','Monthly fixed cost','Cost per visit','Visit lag in months']);
 labels(s,'G8:G16',[140,14,10,.90,1.04,.96,6000,75,1]);style(s,'G8:G16').horizontalAlignment='right';
 format(s,'G8:G10',usd);format(s,'G11:G13',pct);format(s,'G14:G15',usd);format(s,'G16','0');
 note(s,'B13','Enter 50 for 50% and 100 for the full spending amount.');
 note(s,'B14','The share applies to both savings and losses.');
 note(s,'B15','Source: VC-01 starter.csv, S2:V2 and F2:L2.');
 note(s,'B16','The process cutoff determines the member payment factor.');
 val(s,'B18','Input review');
 cf(s,'G8:G16','COUNT(G8)=0');
 set(s,'C18','IF(COUNTIFS(D8:D11,"Valid")<>4,"Review terms",IF(OR(COUNT(G8:G16)<>9,COUNTIFS(G22:G33,"Valid")<>12),"Check source","Complete"))');
 cf(s,'C18','C18<>"Complete"');
 band(s,'B19:G19','Fictional workload for 12 months',true);
 header(s,'B21:G21',['Service month','Members','Visits','Process (%)','Outside spending ($)','Review']);
 for(let i=22;i<=33;i++){
  set(s,'G'+i,'IF(COUNT(B'+i+':F'+i+')<5,"Missing value",IF(B'+i+'<>ROWS($B$22:B'+i+'),"Check month",IF(OR(C'+i+'<1,MIN(D'+i+':F'+i+')<0,E'+i+'>100),"Check value","Valid")))');
 }
 cf(s,'G22:G33','G22<>"Valid"');
 range(s,'B22:F33').values=months;style(s,'B22:F33').horizontalAlignment='right';
 format(s,'B22:D33','#,##0');format(s,'E22:E33','0"%"');format(s,'F22:F33',usd);
 cf(s,'B22:F33','COUNT(B22)=0');
 note(s,'B35','Source: VC-01 months.csv, rows 2–13. Outside spending affects only the annual settlement.');
}
function makeCal(s){
 init(s,'Service earnings and cash collection calendar',[29,...cols.map(()=>15)],62,'#8FA5B5');
 s.freezePanes.freezeRows(5);s.freezePanes.freezeColumns(2);
 val(s,'B5','Month');header(s,'C5:R5');format(s,'C5:R5','"M"0');
 band(s,'B6:R6','Service activity');
 labels(s,'B7:B11',['Members','Visits','Process (%)','Outside spending','Payment factor']);
 band(s,'B12:R12','Expenses paid that month');
 labels(s,'B13:B15',['Fixed cost','Variable cost','Total cost']);
 band(s,'B16:R16','Earnings and margin');
 labels(s,'B17:B24',['Visit revenue','Linked base payment','Settlement earned','Linked revenue','Visit margin','Linked margin','Visit margin to date','Linked margin to date']);
 band(s,'B25:R25','Receipts and cash balances');
 labels(s,'B26:B36',['Visit receipts','Linked base receipts','Settlement paid','Visit opening cash','Visit closing cash','Linked opening cash','Linked closing cash','Visit amount pending','Linked amount pending','Linked less visit cash','Chart month']);
 band(s,'B37:C37','Selected terms');band(s,'E37:G37','Fixed payment terms');band(s,'I37:K37','Common costs');
 labels(s,'B38:B41',['Linked lag in months','Share (%)','Spending scale (%)','Initial cash']);
 ['Lag','Share','Scale','Opening'].forEach((v,i)=>link(s,'C'+(38+i),'Terms!C'+(8+i)));
 format(s,'C39:C40','0"%"');format(s,'C41',usd);
 labels(s,'E38:E43',['Visit fee','Member rate','Benchmark','Cutoff','Higher factor','Lower factor']);
 labels(s,'I38:I40',['Fixed cost','Per visit','Visit lag']);
 for(let i=0;i<9;i++)link(s,i<6?'G'+(38+i):'K'+(32+i),'Terms!G'+(8+i));
 format(s,'G38:G40',usd);format(s,'G41:G43',pct);format(s,'K38:K39',usd);
 band(s,'B45:C45','Annual settlement');
 labels(s,'B46:B49',['Benchmark amount','Scaled outside spending','Benchmark less spending','Linked settlement']);
 set(s,'C46','SUM(C7:N7)*G40');set(s,'C47','SUM(C10:N10)*C40/100');set(s,'C48','C46-C47');set(s,'C49','ROUND(C48*C39/100,2)');
 format(s,'C46:C49',usd);sumrow(s,'B49:C49');
 format(s,'C7:N8','#,##0');format(s,'C9:N9','0"%"');format(s,'C10:N10',usd);format(s,'C11:N11',pct);
 for(const a of ['C13:R15','C17:R24','C26:R35'])format(s,a,plain);
 for(const k of [15,17,20,22,24,30,32,35])format(s,'C'+k+':R'+k,usd);
 for(const k of [15,20,30,32])sumrow(s,'B'+k+':R'+k);
 cols.forEach((c,i)=>{
  const p=cols[i-1], f=(r,t)=>set(s,c+r,t);
  if(i<12){
   [5,7,8,9,10].forEach((r,j)=>link(s,c+r,'Terms!'+'BCDEF'[j]+(22+i)));
   f(11,'IF('+c+'9/100>=$G$41,$G$42,$G$43)');f(13,'$K$38');f(14,c+'8*$K$39');f(15,'SUM('+c+'13:'+c+'14)');
   f(17,c+'8*$G$38');f(18,'ROUND('+c+'7*$G$39*'+c+'11,2)');f(19,'IF('+c+'$5=$N$5,$C$49,0)');
   f(20,'SUM('+c+'18:'+c+'19)');f(21,c+'17-'+c+'15');f(22,'ROUND('+c+'20-'+c+'15,2)');
   for(const j of [21,22])f(j+2,'ROUND(SUM($C'+j+':'+c+j+'),2)');
  }else f(5,p+'5+1');
  f(26,'SUMIFS($C17:$N17,$C$5:$N$5,'+c+'$5-$K$40)');
  f(27,'SUMIFS($C18:$N18,$C$5:$N$5,'+c+'$5-$C$38)');
  f(28,'IF('+c+'$5=$O$5+$C$38,$C$49,0)');
  f(29,i?p+'30':'$C$41');f(30,'ROUND('+c+'29+'+c+'26-'+c+'15,2)');
  f(31,i?p+'32':'$C$41');f(32,'ROUND('+c+'31+SUM('+c+'27:'+c+'28)-'+c+'15,2)');
  f(33,'ROUND(SUM($C17:'+c+'17)-SUM($C26:'+c+'26),2)');
  f(34,'ROUND(SUM($C20:'+c+'20)-SUM($C27:'+c+'28),2)');
  f(35,'ROUND('+c+'32-'+c+'30,2)');f(36,'"M"&'+c+'5');
 });
 header(s,'B51:D51',['Annual and cash results','Per visit','Linked']);
 labels(s,'B52:B62',['Ordinary earnings','Annual settlement','Earned revenue','Service costs','Operating margin','Margin (%)','Cash at month 12','Pending at month 12','First low month','Lowest closing cash','Cash at month 16']);
 for(const [c,ordinary,close,pending] of [['C',17,30,33],['D',18,32,34]]){
  const line='C'+close+':R'+close;
  const annual=['SUM(C'+ordinary+':N'+ordinary+')',c==='C'?'0':'C49','SUM('+c+'52:'+c+'53)','SUM(C15:N15)','ROUND('+c+'54-'+c+'55,2)','IFERROR('+c+'56/'+c+'54,"n.a.")','N'+close,'N'+pending,'MATCH('+c+'61,'+line+',0)','MIN('+line+')','R'+close];
  annual.forEach((t,i)=>set(s,c+(52+i),t));
 }
 format(s,'C52:D62',usd);format(s,'C57:D57',pct);format(s,'C60:D60','"M"0');style(s,'B57:D57').font.italic=true;
 sumrow(s,'B56:D56');
}
function makeSummary(s){
 init(s,'VC-01 payment comparison for one year of service',[25,16,16,2.2,15,15,16,16,16],44,navy);
 band(s,'B5:D5','Earned margin and cash ($)',true);
 header(s,'B7:D7',['Measure','Per visit','Linked']);
 labels(s,'B8:B18',['Ordinary earnings','Annual settlement','Earned revenue','Service costs','Operating margin','Margin (%)','Cash at month 12','Pending at month 12','First low month','Lowest closing cash','Cash at month 16']);
 range(s,'C8:D18').formulas=Array.from({length:11},(_,i)=>['=Calendar!C'+(52+i),'=Calendar!D'+(52+i)]);
 format(s,'C8:D18',usd);format(s,'C13:D13',pct);format(s,'C16:D16','"M"0');
 style(s,'B13:D13').font.italic=true;
 for(const k of [12,14,18])sumrow(s,'B'+k+':D'+k);
 cf(s,'C14:D14','C14<0');cf(s,'C17:D17','C17<0');
 labels(s,'B20:B22',['Linked lag in months','Share of difference','Outside spending scale']);
 range(s,'C20:C22').formulas=[['=Calendar!C38'],['=Calendar!C39'],['=Calendar!C40']];
 format(s,'C20','0');format(s,'C21:C22','0"%"');
 val(s,'D19','Input review');style(s,'D19').font.bold=true;
 set(s,'D20','Terms!C18');cf(s,'D20','D20<>"Complete"');
 band(s,'B24:D24','Cumulative margin ($)',true);band(s,'F24:J24','Month-end cash and pending balances ($)');
 header(s,'B26:D26',['Month','Per visit','Linked']);header(s,'F26:J26',['Visit cash','Linked cash','Linked − visit','Visit pending','Linked pending']);
 cols.forEach((c,i)=>{
  const r=27+i;
  set(s,'B'+r,'Calendar!'+c+'36');
  if(i<12)range(s,'C'+r+':D'+r).formulas=[['=Calendar!'+c+'23','=Calendar!'+c+'24']];
  range(s,'F'+r+':J'+r).formulas=[[30,32,35,33,34].map(j=>'=Calendar!'+c+j)];
 });
 style(s,'B27:B42').horizontalAlignment='center';format(s,'C27:D38',plain);format(s,'F27:J42',plain);
 for(const r of [27,38,42]){
  if(r!==42)format(s,'C'+r+':D'+r,usd);format(s,'F'+r+':J'+r,usd);
 }
 sumrow(s,'B38:D38');sumrow(s,'F38:J38');sumrow(s,'F42:J42');
 cf(s,'F27:G42','F27<0');
 note(s,'B44','Edit Terms C8:C11. Service ends in month 12. Negative pending balances are amounts owed. Resolve any input warning before using results.');
}
function marginChart(s){
 assert.deepEqual(range(s,'B26:D26').values[0],['Month','Per visit','Linked']);
 for(const [j,[m,a,b]] of range(s,'B27:D38').values.entries()){
  assert.equal(m,'M'+(j+1));assert.equal(typeof a,'number');assert.equal(typeof b,'number');
 }
 const chart=s.charts.add('line',range(s,'B26:D38'));
 chart.setPosition('F5','J22');
 chart.title='Cumulative operating margin ($)';
 chart.titleTextStyle.typeface=face;chart.titleTextStyle.fontSize=13;
 const textStyle={typeface:face,fontSize:12};
 chart.legend={position:'top',textStyle};
 chart.xAxis={axisType:'textAxis',textStyle};
 chart.yAxis={numberFormatCode:'$#,##0;($#,##0);$0',numberFormatSourceLinked:false,textStyle};
 assert.equal(chart.series.items.length,2);
 chart.series.items.forEach((sr,i)=>{
  const color=i?blue:navy;
  sr.line={fill:color,style:i?'solid':'dashed',width:2.5};sr.fill=color;
  console.log(sr.formula,sr.categoryFormula);
 });
}
async function examine(w){
 const t=await w.inspect({kind:'table',range:'Summary!B7:D18',include:'values,formulas',tableMaxRows:12,tableMaxCols:3,maxChars:850});
 console.log(t.ndjson);
 const err=await w.inspect({kind:'match',searchTerm:'#REF!|#DIV/0!|#VALUE!|#NAME\\?|#N/A|#NUM!|#NULL!|#SPILL!|#CALC!', options:{useRegex:true,maxResults:25},summary:'Formula error scan'});
 console.log(err.ndjson);
 for(const s of ['Summary','Calendar','Terms']){
  const sheet=w.worksheets.getItem(s);
  for(const row of sheet.getUsedRange().values)for(const v of row)if(typeof v==='string')assert(!/^#(REF!|DIV|VALUE|NAME|N\/A|NUM!|NULL!|SPILL|CALC)/.test(v),s+': '+v);
 }
}
const near=(actual,expected,msg,tol=1e-7)=>assert(Number.isFinite(actual)&&Math.abs(actual-expected)<=tol,msg+' observed '+actual+' expected '+expected);
async function assess(w){
 const s=w.worksheets.getItem('Summary'),c=w.worksheets.getItem('Calendar'),t=w.worksheets.getItem('Terms');
 assert.deepEqual(range(t,'B22:F33').values,months);
 assert.equal(range(t,'C22:C33').values.flat().reduce((a,b)=>a+b),12000);
 assert.equal(range(t,'D22:D33').values.flat().reduce((a,b)=>a+b),1200);
 assert.equal(range(t,'F22:F33').values.flat().reduce((a,b)=>a+b),114000);
 assert.equal(s.charts.items.length,1);
 assert.deepEqual(s.charts.items[0].series.items.map(sr=>sr.formula.replaceAll("'","")),['Summary!$C$27:$C$38','Summary!$D$27:$D$38']);
 const summary=await matrix('results/summary.csv','A2:O29');
 const cash=await matrix('results/cash.csv','A2:M449');
 let count=0;
 for(const [j,row] of summary.entries()){
  const visit=row[0]==='visit',k=visit?'C':'D';
  if(!visit)range(t,'C8:C10').values=row.slice(1,4).map(x=>[+x]);
  w.recalculate();
  assert.equal(cell(s,'D20'),'Complete');
  const where=row.slice(0,4).join(',');
  row.slice(4).forEach((x,i)=>near(cell(s,k+(8+i)),+x/(i===5?100:1),where+' metric '+i));
  cols.forEach((m,i)=>{
   const r=cash[16*j+i];
   assert.deepEqual(r.slice(0,5).map(String),[...row.slice(0,4),i+1].map(String));
   const ids=visit?[17,null,15,26,null,21,33,30]:[18,19,15,27,28,22,34,32];
   ids.forEach((addr,n)=>near(addr===null?0:(cell(c,m+addr)??0),+r[5+n],where+' m'+(i+1)+' r'+addr));
   near(cell(s,(visit?'F':'G')+(27+i)),+r[12],where+' cash '+i);
   if(i<12)near(cell(s,k+(27+i)),cash.slice(16*j,16*j+i+1).reduce((a,x)=>a+(+x[10]),0),where+' series '+i);
   count++;
  });
 }
 const reset=()=>{range(t,'C8:C11').values=control.map(v=>[v]);w.recalculate()};
 reset();
 for(const [a,v,expect] of [['C8',null,'Review terms'],['C8',2,'Review terms'],['C8',0,'Complete'],['C9',0,'Complete'],['C9',130,'Review terms'],['C10',null,'Review terms'],['C11',0,'Complete'],['C11',-1,'Review terms'],['D33',null,'Check source']]){
  const prior=cell(t,a);val(t,a,v);w.recalculate();assert.equal(cell(s,'D20'),expect,a+'='+v);
  if(a!=='D33')near(cell(s,'C12'),6000,'fixed contract margin');
  if(a==='C8'&&v===0)near(cell(s,'D14'),37131.2,'same month receipts');
  if(a==='C9'&&v===0)near(cell(s,'D12'),7131.2,'no settlement');
  if(a==='C11'&&v===0)near(cell(s,'D18'),10131.2,'zero opening cash');
  val(t,a,prior);w.recalculate();
 }
 for(const [a,v] of [['B30',7],['B30',null],['C31',0],['F31',-100],['G11',null]]){
  const prior=cell(t,a);val(t,a,v);w.recalculate();assert.equal(cell(s,'D20'),'Check source',a);val(t,a,prior);w.recalculate();
 }
 for(const [opening,low] of [[39703,-.8],[39704,.2]]){
  val(t,'C11',opening);w.recalculate();near(cell(s,'D17'),low,'whole-dollar threshold');
  near(cell(s,'D12'),10131.2,'opening cash cannot change margin');
 }
 reset();
 val(t,'E33',90);w.recalculate();
 near(cell(s,'D38'),11228.8,'M12 process reaches threshold');
 near(cell(s,'D14'),-3894.4,'receipt after M12');
 val(t,'E33',87);reset();near(cell(s,'D12'),10131.2,'restoration');
 // Deliberate boundary probes on this disposable in-memory copy, never on the source.
 val(t,'G8',0);w.recalculate();
 assert.equal(cell(s,'C13'),'n.a.');near(cell(s,'D12'),10131.2,'unaffected linked margin');
 val(t,'G8',140);val(t,'G14',6500);w.recalculate();
 near(cell(s,'C13'),0,'zero margin with positive revenue');near(cell(s,'D12'),4131.2,'shared cost increase');
 val(t,'G14',6000);reset();
 near(cell(s,'C12'),6000,'restored fee');near(cell(s,'D38'),10131.2,'restored chart');
 near(cell(s,'D14'),-3894.4,'restored cash');
 assert.equal(cell(s,'D20'),'Complete');assert.deepEqual(range(t,'B22:F33').values,months);
 console.log('Recalculated 28 contract rows and '+count+' monthly records. Missing, invalid, zero, cutoff and restored inputs verified.');
}
if(mode==='build'){
 const w=Workbook.create();
 const [s,c,t]=['Summary','Calendar','Terms'].map(n=>w.worksheets.add(n));
 makeTerms(t);makeCal(c);makeSummary(s);w.recalculate();await examine(w);
 marginChart(s);w.recalculate();await examine(w);
 const out=await SpreadsheetFile.exportXlsx(w);await out.save(target);
}else{
 const w=await SpreadsheetFile.importXlsx(await FileBlob.load(target));w.recalculate();await examine(w);
 await assess(w);
 if(preview)for(const [sheetName,area] of [['Summary','A1:J44'],['Terms','A1:G35'],['Calendar','A1:J36'],['Calendar','K5:R36'],['Calendar','A37:K62']]){
  const im=await w.render({sheetName,range:area,scale:1,format:'png'});
  await fs.writeFile(path.join(preview,sheetName+area.split(':')[0]+'.png'),new Uint8Array(await im.arrayBuffer()));
 }
}
