// Optional DOM simulation. Verifies all cards and the visible household rows without a browser.
const html=require('fs').readFileSync(__dirname+'/results/family_options.html','utf8');
const script=html.split('<script>')[1].split('</script>')[0];
const document={
 nodes:{},createElement(name){return {name,children:[],append(...kids){this.children.push(...kids)},
 replaceChildren(){this.children=[]},focus(){}}},
 getElementById(k){
  if(!this.nodes[k]){const e=this.createElement('div');this.nodes[k]=e;
   e.value=({windows:'middle_late',duration:'45',bus_delay:'45',move_limit:'0',plan:'historical'})[k]}
  return this.nodes[k]
 }
};
const checks=[
 'let count=0;',
 'for(const row of data.scheduling){',
 ' for(const k of Object.keys(defaults)){get(k).value=String(row[k]);get(k).onchange()}',
 ' Object.keys(fields).forEach((k,i)=>{if(get("cards").children[i].children[0].textContent!==String(row[k]))throw Error("card")});',
 ' const assignments=data.appointments.filter(a=>Object.keys(defaults).every(k=>a[k]===row[k]));',
 ' if(get("rows").children.length!==8||assignments.length!==8)throw Error("rows");',
 ' assignments.forEach((a,i)=>{const t=get("rows").children[i].children;',
 ' if(t[0].textContent!==a.family||t[4].textContent!==nameTime[a.original]||t[5].textContent!==nameTime[a.final]||t[6].textContent!==clock(a.return_at))throw Error("assignment")});',
 ' count++;',
 '}get("reset").onclick();if(get("cards").children[1].children[0].textContent!=="4")throw Error("reset");',
 'return count;'
].join('\n');
console.log('Family planner states checked with simulated elements',Function('document',script+checks)(document));
