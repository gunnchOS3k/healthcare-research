"use strict";
const counties=["Lake","LaPorte","Porter"];
const rules=["point_joint","lower_joint","upper_joint","point_broadband","point_device"];
function compareAtlas(data,t,m,rule) {
  const max=data.thresholds[data.thresholds.length-1];
  if(!Number.isInteger(t)||t<1||t>max||!Number.isInteger(m)||m<0||m>3||!rules.includes(rule))
    throw Error("Invalid atlas controls");
  const active=data.rows.filter(r=>r.n>0);
  const eligible=active.filter(r=>r.n>=t).sort((a,b)=>a.rank[rule]-b.rank[rule]);
  const omitted=active.filter(r=>r.n<t);
  const sortN=pool=>pool.map(r=>r.n).sort((a,b)=>b-a);
  let stop=sortN(active)[9]+1;
  const chosen=new Set();
  const gaps=[];
  if(eligible.length<10)gaps.push("Only "+eligible.length+" tracts qualify for ten places");
  for(const c of counties){
    const pool=eligible.filter(r=>r.county===c);
    if(m>0)stop=Math.min(stop,1+sortN(active.filter(r=>r.county===c))[m-1]);
    if(pool.length<m)gaps.push(c+" has "+pool.length+" of "+m+" required");
    for(const r of pool.slice(0,m))chosen.add(r.id);
  }
  for(const r of eligible)if(chosen.size<10)chosen.add(r.id);
  const selected=gaps.length?[]:eligible.filter(r=>chosen.has(r.id));
  const reference=active.filter(r=>r.rank.point_joint<=10).sort((a,b)=>a.rank.point_joint-b.rank.point_joint);
  const left=reference.filter(r=>!chosen.has(r.id));
  const total=(rows,k)=>rows.reduce((v,r)=>v+r[k],0);
  const next=selected.length?Math.min(...selected.map(r=>r.n))+1:null;
  return {rule,t,m,eligible,selected,reference,gaps,stop,next,omitted,
          left:gaps.length?[]:left,retained:gaps.length?null:10-left.length,
          removed:["n","b","d"].map(k=>total(omitted,k)),sums:["n","b","d"].map(k=>total(selected,k))};
}
