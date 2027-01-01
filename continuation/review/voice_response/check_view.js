// Optional offline control-state traversal with Node and minimal in-memory element objects.
const source=require('fs').readFileSync(__dirname+'/results/dashboard.html','utf8');
const script=source.split('<script>')[1].split('</script>')[0];
const elements={};
function createElement(tag){
 return {tag, children:[], set id(v){elements[v]=this;}, setAttribute(){}, focus(){},
    append(el){this.children.push(el);}, replaceChildren(...children){this.children=children;}};
}
const document={createElement,getElementById(k){return elements[k]||=createElement('div');}};
const text = `
let count=0;
for(let k of Object.keys(config)){
  openStudy(k);
  const cfg=config[k];
  for(const r of data[k]){
    for(const field of cfg.keys){const pick=$('control-'+field);pick.value=r[field];pick.onchange();}
    cfg.cards.forEach(([q],i)=>{
      if($('cards').children[i].children[0].textContent!==format(r[q]))throw Error('card mismatch');
    });
    let log=$('ledger').children[0].children[1];
    if(!log.children.length)throw Error('empty table');
    count++;
  }
}
return count;`;
console.log('Offline dashboard states checked',Function('document',script+text)(document));
