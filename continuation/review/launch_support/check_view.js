// Optional simulated element traversal. This does not test a browser renderer.
const html=require('fs').readFileSync(__dirname+'/results/dashboard.html','utf8');
const source=html.split('<script>')[1].split('</script>')[0];
const nodes={};
function createElement(tag){
 return {tag,children:[],set id(id){nodes[id]=this},setAttribute(){},
         append(...children){this.children.push(...children)},replaceChildren(){this.children=[]}};
}
const document={createElement,getElementById(id){return nodes[id]||=createElement('div')}};
const tests=[
 'let count=0;',
 'for(const key in configs){',
 ' get(key).onclick();const spec=configs[key];',
 ' for(const row of data[key]){',
 '  for(const field of Object.keys(state)){const c=get("control-"+field);c.value=String(row[field]);c.onchange()}',
 '  Object.keys(spec.cards).forEach((k,i)=>{if(get("cards").children[i].children[0].textContent!==String(row[k]))throw Error("wrong card")});',
 '  spec.details.forEach(([name,title,fields],i)=>{',
 '    const tr=get("tables").children[i].children[1].children[0].children[1].children;',
 '    const match=data[name].filter(z=>Object.keys(state).every(k=>z[k]===row[k]));',
 '    if(!tr.length||tr.length!==match.length)throw Error("incorrect trace");',
 '    tr.forEach((r,j)=>fields.split(" ").forEach((k,n)=>{if(match[j][k]===undefined||r.children[n].textContent!==String(match[j][k]))throw Error("wrong trace cell")}));',
 '  });count++;',
 ' }',
 '}return count;'
].join('\n');
console.log('Dashboard states checked with simulated elements',Function('document',source+tests)(document));
