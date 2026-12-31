import {parseSame} from './codec.mjs?v=1.4.0';
import {STATES} from './locations.mjs?v=0.3.0';
const $=id=>document.getElementById(id);
export function atlas({rows,translate,toast}){
  let shapes;
  const geo=$('counties'),state=$('atlas-state'),county=$('county');
  function select(){
    for(const path of geo.children)path.classList.toggle('chosen',path.dataset.code===county.value);
    $('county-code').textContent=county.value;
    $('add-area').disabled=!county.value;
  }
  function render(){
    if(!shapes)return;
    geo.replaceChildren();county.replaceChildren();
    const known=new Map(rows().filter(row=>row[2]===state.value).map(row=>[row[0].slice(1),row[1]]));
    for(const [code,name] of known){
      if(!shapes[code]||code.endsWith('000'))continue;
      const path=document.createElementNS(geo.namespaceURI,'path');
      path.setAttribute('d',shapes[code][1]);path.dataset.code='0'+code;
      path.onclick=()=>{county.value='0'+code;select();};
      const title=document.createElementNS(geo.namespaceURI,'title');
      title.textContent=name;path.append(title);geo.append(path);
      county.add(new Option(name+' · 0'+code,'0'+code));
    }
    const {x,y,width,height}=geo.getBBox();
    geo.setAttribute('viewBox',[x-10,y-10,width+20,height+20].join(' '));
    geo.hidden=!county.length;
    const current=$('locations').value.split(/[,\s]/)[0];
    if([...county.options].some(o=>o.value===current))county.value=current;
    select();
  }
  $('atlas').ontoggle=async()=>{
    if(!$('atlas').open)return;
    try{
      shapes??=await (await fetch('./data/counties.json')).json();
      const states=new Set(rows().filter(r=>shapes[r[0].slice(1)]).map(r=>r[2]));
      state.replaceChildren(...[...states].sort().map(ab=>new Option(translate(STATES[ab]||ab),ab)));
      const code=$('locations').value.slice(1,6);
      state.value=rows().find(r=>r[0].slice(1)===code)?.[2]||'CA';
      if(!state.value)state.selectedIndex=0;
      render();
    }catch{toast('Unavailable',true);}
  };
  state.onchange=render;county.onchange=select;
  $('add-area').onclick=()=>{
    const list=$('locations').value.split(/[,\s]+/).filter(Boolean);
    if(!county.value||list.includes(county.value))return;
    if(list.length>=31)return toast('A header can include at most 31 location codes.',true);
    $('locations').value=[...list,county.value].join(', ');
    $('locations').dispatchEvent(new Event('input'));
  };
  function update(header){
    const area=$('utc-window'),diff=$('differences');
    area.replaceChildren();diff.replaceChildren();
    if(!header)return;
    const date=new Date($('issued').value+'Z');
    if(!Number.isFinite(+date))return;
    const minutes=60*Number(header.duration.slice(0,2))+Number(header.duration.slice(2));
    const end=new Date(+date+minutes*60000);
    function line(label,value){
      const row=document.createElement('div'),code=document.createElement('bdi');
      code.dir='ltr';code.textContent=value;row.append(translate(label),' ',code);return row;
    }
    const utc=t=>t.toISOString().slice(0,16).replace('T',' ')+' UTC';
    area.append(line('Issued / UTC',utc(date)),line('Expires',utc(end)));
    const raw=$('other-header').value.trim();
    if(!raw)return;
    const other=parseSame(raw);
    if(!other){diff.textContent='⚠ ZCZC-…';return;}
    const fields={origin:'Originator',event:'Event',locations:'SAME location codes',duration:'Valid for',issued:'Issued / UTC',sender:'Station ID'};
    for(const [field,name] of Object.entries(fields)){
      const a=String(header[field]),b=String(other[field]);
      diff.append(line(name,a===b?'✓ '+a:a+' ≠ '+b));
    }
  }
  return update;
}
