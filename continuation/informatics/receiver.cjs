// No writer imports or expected values. Bindings are limited to two local profiles.
'use strict';
const fs = require("node:fs");
const root="https://example.org/fhir/", units="http://unitsofmeasure.org";
function check(ok,field) { if(!ok) throw new Error(field); }
function second(s) {
  check(/^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(Z|[+-]\d\d:\d\d)$/.test(s) &&
        Number.isFinite(Date.parse(s)), "timestamp");
  return Date.parse(s)/1000;
}
function receive({wire:b,session:s}) {
  check(b.resourceType==="Bundle" && b.type==="collection","envelope");
  const index=new Map();
  for (let {resource:r,fullUrl:u} of b.entry) {
    check(!index.has(u), "duplicate reference");
    check(u===root+r.resourceType+"/"+r.id && /^[A-Za-z0-9.-]{1,64}$/.test(r.id),"identity");
    index.set(u,r);
  }
  const rows={};
  if(!s) {
    check(index.size===5,"size");
    let people=0;
    for(let r of index.values()) {
      if(r.resourceType==="Patient") {
        people++;
        check(typeof r.active==="boolean","active");
        rows["Patient/"+r.id]={active:r.active};
      } else {
        check(r.resourceType==="Encounter" && r.status==="finished","type/status");
        check(r.class?.system==="http://terminology.hl7.org/CodeSystem/v3-ActCode" &&
              r.class?.code==="AMB","class");
        const p=index.get(r.subject?.reference);
        check(p?.resourceType==="Patient","subject");
        const start=second(r.period.start),end=second(r.period.end),q=r.length;
        check(q.system===units && q.code==="min" && q.unit==="min","unit");
        check(end>start && Number.isInteger(q.value) && end-start===q.value*60,"duration");
        rows["Encounter/"+r.id]={patient:p.id,start,end,minutes:q.value};
      }
    }
    check(people===2,"patient count");
  } else {
    const lab=root+"CodeSystem/lab-motion", device=root+"Device/"+s.device_id;
    const prov=index.get(root+"Provenance/"+s.session_id);
    check(index.size===s.minutes+2 && index.get(device)?.status==="active","inventory");
    check(prov?.agent?.length===1 && prov.agent[0].who.reference===device,"agent");
    check(second(prov.recorded)===second(s.recorded_utc),"recorded");
    const targets=new Set(prov.target.map(t=>t.reference));
    check(prov.target.length===s.minutes,"target count");
    function code(c,sys=lab) {
      check(c?.coding?.length===1 && c.coding[0].system===sys,"coding");
      return c.coding[0].code;
    }
    for(let i=1;i<=s.minutes;i++){
      const u=root+"Observation/"+s.session_id+"-"+String(i).padStart(3,"0"),o=index.get(u);
      check(targets.has(u) && o?.status==="final","target");
      check(o.device?.reference===device && code(o.code)==="mean-absolute-gyro-x","device or measurement");
      const a=second(s.start_utc)+60*(i-1);
      check(second(o.effectivePeriod.start)===a && second(o.effectivePeriod.end)===a+59,"window");
      check(o.component.length===2,"components");
      const c=new Map(o.component.map(t=>[code(t.code),t.valueInteger]));
      const r=c.get("received-packets"),n=c.get("expected-packets");
      check(n===s.packets_per_minute && Number.isInteger(r) && r>=0 && r<=n,"counts");
      const quantity=Object.keys(o).filter(k=>k.startsWith("value"));
      let speed=null;
      if (r===0) {
        check(!quantity.length,"missing with value");
        check(code(o.dataAbsentReason,"http://terminology.hl7.org/CodeSystem/data-absent-reason")==="unknown","reason");
      } else {
        check(quantity.length===1 && quantity[0]==="valueQuantity" && !("dataAbsentReason" in o),"measured without quantity");
        const q=o.valueQuantity;
        check(q.system===units && q.unit==="deg/s" && q.code==="deg/s","units");
        check(Number.isFinite(q.value) && q.value>=0,"speed");
        speed=q.value;
      }
      rows[i]={speed,expected:n,received:r};
    }
  }
  return rows;
}
const inputs=JSON.parse(fs.readFileSync(0,"utf8"));
console.log(JSON.stringify(inputs.map(x=>{
  try{return {rows:receive(x)}}catch(e){return {error:e.message}}
})));
