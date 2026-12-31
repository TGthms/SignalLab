import {spectrum} from './instruments.mjs';
const $=id=>document.getElementById(id);
export function analyzer({input,preview,copy,report,translate}){
  const graph=$('graph'),ctx=graph.getContext('2d'),selector=$('source-select');
  const snapshots=new Map(),pointers=new Map();
  let frozen=false,current,zoom=1,center=.5,drag,lastDistance,lastTime=0,seq=0,rows=[],key='',compare;
  const value=id=>+$(id).value;
  $('pan').oninput=()=>{center=.5/zoom+value('pan')/100*(1-1/zoom);};
  function draw(){
    if($('analyzer').hidden||$('page-tools').hidden)return;
    const n=value('resolution'),live=selector.value==='live';
    if(!frozen||!current){
      const signal=live?input(n):null;
      current=live?(signal||preview()):snapshots.get(selector.value);
    }
    if(!current)return;
    const {samples,sr}=current;
    const at=Math.floor(Math.max(0,samples.length-n)*value('seek')/1000);
    const data=samples.subarray(at,at+n);
    const w=graph.clientWidth,h=graph.clientHeight,scale=Math.min(devicePixelRatio,2);
    if(!w||!h)return;
    if(graph.width!==Math.round(w*scale)||graph.height!==Math.round(h*scale)){
      graph.width=Math.round(w*scale);graph.height=Math.round(h*scale);
    }
    ctx.setTransform(scale,0,0,scale,0,0);
    ctx.fillStyle='#111c18';ctx.fillRect(0,0,w,h);
    const type=$('plot').value,wave=type==='wave',gram=type==='gram';
    const max=sr/2,low=value('band')===2&&max>18000?18000:0;
    const upper=Math.min(max,[max,4000,22000][value('band')]);
    $('band').options[0].textContent='0 – '+max/1000+' kHz';
    $('band').options[2].disabled=max<=18000;
    const span=(wave?data.length*1000/sr:upper-low)/zoom;
    const start=(wave?at*1000/sr:low)+span*(center*zoom-.5);
    const bins=spectrum(data,n);
    const range=wave?'ms':'Hz';
    const index=x=>Math.floor((wave?(start-at*1000/sr+x*span)*sr/1000:(start+x*span)*n/sr));
    const first=wave?0:index(0),end=wave?bins.length:index(1);
    let peak=first;
    for(let i=first;i<end;i++)if(bins[i]>bins[peak])peak=i;
    $('peak').textContent=bins[peak]?(peak*sr/n).toFixed(1)+' Hz · '+((bins[peak]-1)*90).toFixed(1)+' dBFS':'—';
    const H=h-28;
    ctx.strokeStyle='#304339';ctx.lineWidth=1;
    for(let i=1;i<8;i++){ctx.beginPath();ctx.moveTo(i*w/8,0);ctx.lineTo(i*w/8,H);ctx.stroke();}
    const next=[selector.value,sr,n,type,start,span,!!current.live].join('/');
    if(next!==key){rows=[];key=next;}
    function plot(values,color){
      ctx.beginPath();ctx.strokeStyle=color;ctx.lineWidth=1.5;
      for(let x=0;x<w;x++){
        let a=Infinity,b=-Infinity;
        const i=Math.max(0,index(x/w)),j=Math.min(values.length,Math.max(i+1,index((x+1)/w)));
        for(let k=i;k<j;k++){const y=H*(wave?.5-.45*values[k]:1-values[k]);a=Math.min(a,y);b=Math.max(b,y);}
        if(j>i){ctx.lineTo(x,a);ctx.lineTo(x,b);}
      }
      ctx.stroke();
    }
    $('compare-trace').hidden=!compare||compare.sr!==sr||gram;
    if(gram){
      if(live&&current.live){
        if(!frozen){rows.push(bins);if(rows.length>80)rows.shift();}
      }else if(!rows.length||rows.position!==at){
        rows=[];rows.position=at;
        for(let i=0;i<64;i++){
          const offset=at+Math.floor(i*Math.max(0,Math.min(sr*2,samples.length-at-n))/64);
          rows.push(spectrum(samples.subarray(offset,offset+n),n));
        }
      }
      const colors=Array.from({length:64},(_,i)=>'hsl('+(165-i)+' 58% '+(6+i*1.13)+'%)');
      rows.forEach((row,i)=>{
        for(let x=0;x<w;x+=2){
          let v=0;
          for(let k=index(x/w);k<Math.max(index(x/w)+1,index((x+2)/w));k++)v=Math.max(v,row[k]||0);
          ctx.fillStyle=colors[Math.round(v*63)];ctx.fillRect(x,H*i/rows.length,2,Math.ceil(H/rows.length));
        }
      });
    }else{
      if(compare&&compare.sr===sr){
        const reference=wave?compare.samples:spectrum(compare.samples,n);
        plot(reference,'#fa9b72');
      }
      plot(wave?data:bins,'#bdf791');
    }
    ctx.font='12px monospace';ctx.fillStyle='#e3f4da';ctx.textAlign='left';
    ctx.fillText(start.toFixed(1)+' '+range,6,h-8);
    ctx.textAlign='right';ctx.fillText((start+span).toFixed(1)+' '+range,w-6,h-8);
    for(const id of ['mark-a','mark-b']){
      const x=w*value(id)/100;ctx.fillStyle=id==='mark-a'?'#ffe296':'#99dfff';
      ctx.fillRect(x,0,1,H);ctx.fillText(id.at(-1).toUpperCase(),Math.max(14,x-3),16);
    }
    const a=start+span*value('mark-a')/100,b=start+span*value('mark-b')/100;
    $('measure').textContent='A '+a.toFixed(1)+' · B '+b.toFixed(1)+' · Δ '+Math.abs(b-a).toFixed(1)+' '+range;
    $('seek-label').hidden=!!current.live;
    $('band').disabled=wave;
    $('source-name').textContent=current.name||translate(current.live?'Microphone · live':'Signal preview');
    $('source-name').dir='auto';
    $('source-name').title=compare?'A / B':'';
    if($('hardware').closest('details').open){
      const text=report();
      if($('hardware').textContent!==text)$('hardware').textContent=text;
    }
  }
  function tick(t){
    if(t-lastTime>95&&!frozen&&selector.value==='live'){draw();lastTime=t;}if(!$('page-tools').hidden&&!$('analyzer').hidden)raf=requestAnimationFrame(tick);}
  let raf;
  new ResizeObserver(draw).observe(graph);
  $('hardware').closest('details').ontoggle=draw;
  function refresh(){cancelAnimationFrame(raf);draw();tick(performance.now()+100);}
  function resize(factor,pivot=.5){
    const old=zoom;zoom=Math.max(1,Math.min(32,zoom*factor));
    center=Math.max(.5/zoom,Math.min(1-.5/zoom,center+(pivot-.5)*(1/old-1/zoom)));
    $('pan').hidden=zoom===1;
    $('pan').value=zoom===1?50:100*(center-.5/zoom)/(1-1/zoom);
    draw();
  }
  $('plus').onclick=()=>resize(2);$('minus').onclick=()=>resize(.5);
  function move(e){
    if(!pointers.has(e.pointerId))return;
    const x=Math.max(0,Math.min(1,(e.clientX-graph.getBoundingClientRect().left)/graph.clientWidth));
    pointers.set(e.pointerId,x);
    if(pointers.size===2){
      const [a,b]=pointers.values(),distance=Math.abs(b-a);
      if(lastDistance>.01&&distance>.01)resize(distance/lastDistance,(a+b)/2);
      lastDistance=distance;
    }else if(pointers.size===1){
      drag??=Math.abs(x*100-value('mark-a'))<Math.abs(x*100-value('mark-b'))?'mark-a':'mark-b';
      $(drag).value=x*100;draw();
    }
  }
  graph.onpointerdown=e=>{graph.setPointerCapture(e.pointerId);pointers.set(e.pointerId,0);move(e);};
  graph.onpointermove=move;
  graph.onlostpointercapture=e=>{pointers.delete(e.pointerId);drag=null;lastDistance=0;};
  $('analyzer').oninput=draw;
  $('hold').onclick=()=>{frozen=!frozen;$('hold').textContent=frozen?'Resume':'Freeze';draw();};
  function add(entry){
    const id=String(++seq);
    if(snapshots.size>=4){const oldest=snapshots.keys().next().value;snapshots.delete(oldest);selector.remove(1);}
    snapshots.set(id,entry);selector.add(new Option(entry.name,id));selector.value=id;selector.onchange();
  }
  selector.onchange=()=>{current=null;frozen=false;$('hold').textContent='Freeze';$('seek').value=0;key='';draw();};
  $('snapshot').onclick=()=>{
    if(!current)return;
    const n=value('resolution'),at=Math.floor(Math.max(0,current.samples.length-n)*value('seek')/1000);
    compare={name:'A · '+(seq+1),sr:current.sr,samples:current.samples.slice(at,at+n)};
    const previous=selector.value,position=$('seek').value;
    add(compare);
    selector.value=snapshots.has(previous)?previous:'live';selector.onchange();$('seek').value=position;draw();
    $('compare-trace').hidden=false;
  };
  $('clear-snap').onclick=()=>{
    compare=null;snapshots.clear();selector.length=1;$('compare-trace').hidden=true;selector.onchange();
  };
  $('inspect').onchange=async e=>{
    const file=e.target.files[0];e.target.value='';if(!file)return;
    let audio;
    try{
      if(file.size>16*1024*1024)throw Error();
      audio=new AudioContext({sampleRate:48000});
      const buffer=await audio.decodeAudioData(await file.arrayBuffer());
      if(buffer.duration>120)throw Error();
      add({samples:buffer.getChannelData(0).slice(),sr:buffer.sampleRate,name:file.name});
    }catch{
      selector.value='live';current={samples:new Float32Array(1024),sr:48000,name:translate('Could not decode that recording.')};
      frozen=true;$('hold').textContent='Resume';draw();
    }
    finally{await audio?.close();}
  };
  $('copy-device').onclick=()=>copy(report());
  $('expand').onclick=async()=>{
    if(document.fullscreenElement)await document.exitFullscreen();
    else if($('analyzer').classList.contains('expanded'))$('analyzer').classList.remove('expanded');
    else try{await $('analyzer').requestFullscreen();}catch{$('analyzer').classList.add('expanded');}
  };
  document.addEventListener('keydown',e=>{if(e.key==='Escape')$('analyzer').classList.remove('expanded');});
  return refresh;
}
