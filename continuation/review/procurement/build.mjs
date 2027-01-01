// Rebuild a local, fictional procurement exercise from the fixed source history.
import {Workbook,SpreadsheetFile,FileBlob} from "@oai/artifact-tool";
import fs from "node:fs/promises";
import path from "node:path";
import assert from "node:assert/strict";

const root=process.argv[2];
const outfile=process.argv[3];
const preview=process.argv[4];
const wb=Workbook.create();
const bids=wb.worksheets.add("Bids"), source=wb.worksheets.add("Deliveries");
const csv=await fs.readFile(path.resolve(root,"../../supplies/SC-04/inputs/bids.csv"),"utf8");
const raw=csv.trimEnd().split(/\r?\n/).slice(1).map(row=>row.split(",").map((x,i)=>i===0?x:Number(x)));
assert.equal(raw.length,36);
const dark="#243F52",neutral="#F2F2F2",ink="#000000",muted="#445E71",green="#137249";
const font=(color=ink,bold=false,size=10)=>({name:"Helvetica Neue",color,bold,size});
const cell=(s,a)=>s.getRange(a);
function put(s,a,v){cell(s,a).values=[[v]];}
function formula(s,a,v){cell(s,a).formulas=[["="+v]];}
function align(s,a,v){cell(s,a).format.horizontalAlignment=v;}
function format(s,a,f){cell(s,a).setNumberFormat(f);}
function note(s,a,v){put(s,a,v);cell(s,a).format.font=font(muted);}
function mark(s,n){put(s,"A"+n,"x");cell(s,"A"+n).format.font=font("#D8E1E4");}
function section(s,n,end,title) {
  mark(s,n);
  const r=cell(s,"B"+n+":"+end+n);
  r.format.fill="#E5F0F2";
  r.format.font=font(dark,true);
  put(s,"B"+n,title);
}
function table(s,a,arr) {
  const r=cell(s,a);
  r.values=[arr];
  r.format.fill=neutral;
  r.format.font=font(dark,true);
  r.format.horizontalAlignment="center";
}
function layout(s,title,widths,depth,end) {
  s.showGridLines=false;
  const area=cell(s,"A1:"+end+depth);
  area.format.font=font();
  area.format.rowHeight=14;
  area.format.verticalAlignment="center";
  [2.83203125,...widths].forEach((w,i)=>{cell(s,String.fromCharCode(i+65)+"1").format.columnWidth=w;});
  put(s,"B2",title);put(s,"B3",s.name);
  cell(s,"B2").format.font=font(dark,true,14);
  cell(s,"B3").format.font=font(muted,true);
  cell(s,"B2").format.rowHeight=21;
  cell(s,"B2:"+end+"2").format.borders={bottom:{style:"thin",color:dark}};
  mark(s,2);
}
layout(source,"Delivery history",[26,18,15,16,17,17,17],43,"H");
note(source,"B5","Fictional SC-04 monthly records. Keep the source rows and vendor order fixed.");
note(source,"B6","A delivery is late when it is neither on time nor undocumented. The bid price is in illustrative dollars per unit.");
table(source,"B7:H7",["Vendor","Unit price","Month","Ordered","On time","Unknown","Late"]);
mark(source,7);
cell(source,"B8:G43").values=raw;
for(let n=8;n<=43;n++)formula(source,"H"+n,"E"+n+"-F"+n+"-G"+n);
format(source,"C8:C43",'"$"#,##0');
format(source,"D8:H43","0");
align(source,"C8:H43","right");
cell(source,"B8:G43").format.font=font(muted);
source.freezePanes.freezeRows(7);
for (const n of [20,32])cell(source,"B"+n+":H"+n).format.borders={top:{style:"thin",color:"#BED1D5"}};

layout(bids,"Bid comparison",[27,17,16,15,15,15,15,16],33,"I");
section(bids,5,"I","Scoring assumptions");
const assumptions=[
  ["Months included",12,"Choose 12 for a full year or 3 for the final quarter."],
  ["Delivery floor",.85,"A vendor qualifies at or above this rate."],
  ["Credit for A",0,"Enter the share of A’s unknown deliveries to count as timely."],
  ["Credit for B",0,"Apply the same rule separately to B. C has complete records."]
];
assumptions.forEach(([label,v,description],i)=>{
  put(bids,"B"+(6+i),label);put(bids,"C"+(6+i),v);note(bids,"D"+(6+i),description);
});
cell(bids,"C6:C9").format.fill="#FFF0CE";
cell(bids,"C6:C9").format.font=font("#1244AC",true);
cell(bids,"C6").dataValidation={rule:{type:"list",values:["12","3"]}};
bids.dataValidations.add({range:"C7:C9",rule:{type:"decimal",operator:"between",formula1:0,formula2:1}});
format(bids,"C7:C9","0.00%");
align(bids,"C6:C9","right");
put(bids,"B10","Input check");
formula(bids,"C10",'IF(OR(COUNT(C6:C9)<>4,AND(C6<>12,C6<>3),MIN(C7:C9)<0,MAX(C7:C9)>1),"Check inputs","Ready")');
align(bids,"C10","center");
note(bids,"D10","Edit the four amber cells only. Enter percentages from 0% through 100%.");

section(bids,12,"I","Contract performance");
table(bids,"B13:I13",["Vendor","Unit price","Ordered","On time","Late","Unknown","Credited","Delivery"]);
for(let i=0;i<3;i++){
  const n=14+i, p=8+i*12;
  formula(bids,"B"+n,"Deliveries!B"+p);
  formula(bids,"C"+n,"Deliveries!C"+p);
  for(const [dest,col] of [["D","E"],["E","F"],["F","H"],["G","G"]]){
    const total=(start)=>"SUM(Deliveries!"+col+start+":"+col+(p+11)+")";
    formula(bids,dest+n,"IF($C$6=12,"+total(p)+","+total(p+9)+")");
  }
  formula(bids,"H"+n,i<2?"G"+n+"*$C$"+(8+i):"G"+n);
  formula(bids,"I"+n,'IFERROR((E'+n+'+H'+n+')/D'+n+',"n.a.")');
}
cell(bids,"B14:G16").format.font=font(green);
format(bids,"C14:C16",'"$"#,##0');
format(bids,"D14:G16","#,##0");
format(bids,"H14:H16","0.00");
format(bids,"I14:I16","0.00%");
align(bids,"C14:I16","right");
section(bids,18,"I","Bid scores");
table(bids,"B19:I19",["Vendor","Price points","Delivery pts","Margin (pp)","Eligible","Equal","Double","Evidence"]);
for(let n=20;n<=22;n++) {
  const p=n-6;
  formula(bids,"B"+n,"B"+p);
  formula(bids,"C"+n,"100*MIN($C$14:$C$16)/C"+p);
  formula(bids,"D"+n,"I"+p+"*100");
  formula(bids,"E"+n,"D"+n+"-100*$C$7");
  formula(bids,"F"+n,'IF(I'+p+'>=$C$7,"Yes","No")');
  formula(bids,"G"+n,'IF(F'+n+'="Yes",AVERAGE(C'+n+':D'+n+'),"Excluded")');
  formula(bids,"H"+n,'IF(F'+n+'="Yes",(C'+n+'+2*D'+n+')/3,"Excluded")');
  formula(bids,"I"+n,'IF(G'+p+'>0,"Gap","Complete")');
}
format(bids,"C20:E22","0.00");
format(bids,"G20:H22","0.00");
align(bids,"C20:I22","right");
section(bids,24,"I","Highest eligible bid");
table(bids,"B25:D25",["Delivery weight","Leader","Score"]);
for(const [n,col,label] of [[26,"G","Equal to price"],[27,"H","Double price"]]){
  put(bids,"B"+n,label);
  const range=col+"20:"+col+"22";
  formula(bids,"C"+n,'IF($C$10<>"Ready","Check inputs",IF(COUNT('+range+')=0,"No eligible",INDEX(B20:B22,MATCH(MAX('+range+'),'+range+',0))))');
  formula(bids,"D"+n,'IF(OR(C'+n+'="No eligible",C'+n+'="Check inputs"),"n.a.",MAX('+range+'))');
}
align(bids,"C26:C27","center");align(bids,"D26:D27","right");
format(bids,"D26:D27","0.00");
cell(bids,"C26:D27").format.font=font(ink,true);
cell(bids,"C26:D27").format.fill="#EBF5EF";
note(bids,"B29","Price points equal 100 times the lowest bid divided by each price. Delivery points equal 100 times the credited timely rate.");
note(bids,"B30","Margin is delivery points above the floor in percentage points. A gap means that some delivery records are missing.");
note(bids,"B31","Equal and double refer to the weight on delivery. Ties favor lower price, then vendor ID, in the fixed order shown.");
note(bids,"B32","Use only when the input check reads Ready. These fictional SC-04 offers do not authorize an award.");

wb.recalculate();
const check=await wb.inspect({kind:"table",range:"Bids!B25:D27",include:"values,formulas",tableMaxRows:3,tableMaxCols:3});
console.log(check.ndjson.slice(0,450));
const errors=await wb.inspect({kind:"match",searchTerm:"#REF!|#DIV/0!|#VALUE!|#NAME\\?|#N/A|#NUM!|#NULL!|#SPILL!|#CALC!",options:{useRegex:true,maxResults:200}});
console.log(errors.ndjson.slice(0,270));
for(const [sheetName,range] of [["Bids","A1:I33"],["Deliveries","A1:H43"]]) {
  const img=await wb.render({sheetName,range,scale:1.0,format:"png"});
  await fs.writeFile(path.join(preview,sheetName+".png"),new Uint8Array(await img.arrayBuffer()));
}
await(await SpreadsheetFile.exportXlsx(wb)).save(outfile);
const saved=await SpreadsheetFile.importXlsx(await FileBlob.load(outfile));
const t=saved.worksheets.getItem("Bids");
function scenario(inputs,expected){
  cell(t,"C6:C9").values=inputs.map(v=>[v]);
  saved.recalculate();
  const results=cell(t,"C26:C27").values.flat();
  assert.deepEqual(results,expected);
  assert.deepEqual(cell(t,"B14:C16").values,[["A",90],["B",97],["C",105]]);
  console.log("Scenario",inputs,"=>",results);
}
scenario([12,.85,0,0],["B","C"]);
scenario([12,.85,0,1],["B","B"]);
scenario([12,.85,1,0],["A","C"]);
scenario([12,1,0,0],["No eligible","No eligible"]);
scenario([12,0,0,0],["B","C"]);
scenario([12,.85,null,0],["Check inputs","Check inputs"]);
scenario([12,.85,0,1.1],["Check inputs","Check inputs"]);
scenario([6,.85,0,0],["Check inputs","Check inputs"]);
scenario([3,.85,0,0],["B","C"]);
const comparison=await fs.readFile(path.resolve(root,"results/SC-04.csv"),"utf8");
const trials=comparison.trimEnd().split(/\r?\n/).slice(1);
assert.equal(trials.length,108);
for (const row of trials) {
  const fields=row.split(",");
  const [months,floor,a,b,weight]=fields.slice(0,5).map(Number);
  cell(t,"C6:C9").values=[[months],[floor/100],[a/100],[b/100]];
  saved.recalculate();
  assert.equal(cell(t,"C"+(25+weight)).values[0][0],fields[5]==="none" ? "No eligible" : fields[5]);
  const calculated=cell(t,"B20:I22").values;
  for (const [j,record] of calculated.entries()){
    assert(Math.abs(record[2]-Number(fields[7+j]))<0.000001);
    if(record[4]==="Yes") assert(Math.abs(record[4+weight]-Number(fields[10+j]))<0.000001);
    else assert.equal(record[4+weight],"Excluded");
  }
}
console.log("Verified all 108 choices, including rates, available scores and leaders");
scenario([12,.85,0,0],["B","C"]);
