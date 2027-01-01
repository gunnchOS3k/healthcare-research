"use strict";
function calculate(rows,first,second,budget,rate) {
  if(![60000,90000,120000].includes(budget)||!Number.isInteger(rate)||rate<0||rate>100||rate%5)
    throw Error("Invalid comparison setting");
  const get=name=>{
    const p=rows.find(row=>row.name===name);
    if(!p) throw Error("Plan unavailable");
    return p;
  };
  const parts=name=>name==="none"?[]:name.split("+");
  const a=get(first), b=get(second);
  const merged=[...new Set(parts(first).concat(parts(second)))].sort().join("+")||"none";
  const u=get(merged);
  const common=a.add+b.add-u.add;
  const x=Math.floor(rate*a.add/100),y=Math.floor(rate*b.add/100);
  const low=Math.max(0,x+y-u.add), high=Math.min(x,y,common);
  if(common<0||common>Math.min(a.add,b.add)||low>high) throw Error("Inconsistent sets");
  const assess=p=>({...p,slack:budget-p.cost,eff:p.cost?p.add*10000/p.cost:null,
    gross:p.add+p.repeat, floor:Math.min(...p.counties)});
  return {a:assess(a),b:assess(b),u:assess(u),common,left:a.add-common,right:b.add-common,
    x,y,low,high,newLow:y-high,newHigh:y-low,delta:b.add-a.add,costDelta:b.cost-a.cost};
}
