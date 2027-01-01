// Only construct local file links, no remote reads or authored HTML execution.
function writeInline(holder,text,x){
 const parts=/\[([^\]]+)\]\(([^)]+)\)|\*\*([^*]+)\*\*|`([^`]+)`/g;
 let last=0;
 for(const m of text.matchAll(parts)){
  holder.append(text.slice(last,m.index));
  if(m[1]){
   let url=m[2];
   if(!/^[\w.+\-/]+$/.test(url)||url.startsWith('/'))holder.append(m[1]+(url.startsWith('https:')?' (external reference)':''));
   else {
    const node=el('a',m[1],holder);
    node.href=(x.num==='Linked'?'../'+x.source:x.id)+'/'+url;
    node.target='_blank';node.rel='noopener noreferrer'
   }
  }else el(m[3]?'strong':'code',m[3]||m[4],holder);
  last=m.index+m[0].length;
 }
 holder.append(text.slice(last))
}
function articleText(x,key){
 const box=$('prose');let lines=x[key].split('\n'),table=null,pre=null;
 for(let line of lines){
  if(line.startsWith('```')){pre=pre?null:el('pre','',box);continue}
  if(pre){pre.textContent+=line+'\n';continue}
  if(/^\s*\|.*\|\s*$/.test(line)){
   if(/^\s*\|[-: |]+\|\s*$/.test(line))continue;
   let head=!table;
   if(head){
    const wrap=el('div','',box);wrap.className='scroll-table';wrap.tabIndex=0;
    wrap.setAttribute('role','region');wrap.setAttribute('aria-label','Table · '+x.id);
    table=el('table','',wrap);
   }
   const tr=el('tr','',table);
   for(const item of line.trim().slice(1,-1).split('|')){
    const node=el(head?'th':'td','',tr);if(head)node.scope='col';
    writeInline(node,item.trim(),x)
   }
   continue;
  }
  table=null;if(!line.trim())continue;
  let tag=line.startsWith('# ')?'h2':line.startsWith('##')?'h3':'p';
  let lineNode=el(tag,'',box);
  if(key==='board'&&line==='## Evidence to put on the board')lineNode.className='more-prompts';
  writeInline(lineNode,line.replace(/^#+ /,'').replace(/^- /,'• '),x)
 }
}
function printView(){
 const enabled=tab==='Board brief'&&current.num!=='Linked';
 if(enabled)document.body.classList.add('print-brief');
 try{print()}finally{document.body.classList.remove('print-brief')}
}
