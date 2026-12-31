import {practice} from './practice.mjs';
import {analyzer} from './analyzer.mjs';
import {atlas} from './atlas.mjs';
const $=id=>document.getElementById(id);
export function workbench(api){
  const {translate,toast,active,copy}=api;
  function read(key){try{return JSON.parse(localStorage.getItem('signal-lab-'+key));}catch{return null;}}
  function write(key,value){
    try{
      if(value===null)localStorage.removeItem('signal-lab-'+key);
      else localStorage.setItem('signal-lab-'+key,JSON.stringify(value));
      return true;
    }catch{toast('Unavailable',true);return false;}
  }
  const trainer=practice({...api,read,write,active:()=>active()&&!$('practice').hidden});
  const analyze=analyzer(api);
  const updateHeader=atlas(api);
  const presets=read('presets')||[];
  function button(text,fn){
    const b=document.createElement('button');b.className='secondary';b.textContent=text;b.onclick=fn;return b;
  }
  function render(){
    $('presets').replaceChildren();
    presets.forEach(({name,values},i)=>{
      const line=document.createElement('div');line.className='tool-row';
      const apply=button('',()=>api.apply(values));
      const code=document.createElement('code');code.textContent=name;apply.append(code);
      line.append(apply,button('Remove',()=>{presets.splice(i,1);write('presets',presets);render();}));
      $('presets').append(line);
    });
  }
  render();
  $('store').onclick=()=>{
    const values=api.settings(),name=$('preset-name').value.trim()||values.modulation.toUpperCase()+' · '+values.profile;
    const idx=presets.findIndex(x=>x.name===name);
    if(idx>=0)presets.splice(idx,1);
    presets.unshift({name,values});if(write('presets',presets))toast('Saved');
    $('preset-name').value='';render();
  };
  const draft=read('draft');
  if(draft){$('remember').checked=true;api.restore(draft);}
  function save(){const draft=api.draft();if(draft&&$('remember').checked)write('draft',draft);}
  $('remember').onchange=()=>{$('remember').checked?save():write('draft',null);};
  $('message').addEventListener('input',save);window.addEventListener('pagehide',save);
  $('native-share').hidden=!navigator.share;
  $('native-share').onclick=async()=>{try{await navigator.share({url:api.share()});}catch(e){if(e.name!=='AbortError')toast('Unavailable',true);}};
  let tool='analyzer';
  function show(name){
    trainer.stop();
    tool=['analyzer','chat','practice','news'].includes(name)?name:'analyzer';
    document.querySelectorAll('.bench').forEach(node=>node.hidden=node.id!==tool);
    document.querySelectorAll('.tool-tabs button').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.tool===tool)));
    $('tool-status').hidden=!['chat','analyzer'].includes(tool);
    if(tool==='analyzer')analyze();
    if(tool==='practice'){trainer.next();$($('blind').checked?'hear':'key').focus({preventScroll:true});}
    if(tool==='chat')sync();
  }
  document.querySelectorAll('[data-tool]').forEach(b=>b.onclick=()=>api.navigate(b.dataset.tool));
  const messages=new Map();
  function entry(id,text,own,quality){
    const row=document.createElement('article');row.className=own?'outgoing':'incoming';
    const message=document.createElement('pre');message.dir='auto';message.textContent=text;
    const meta=document.createElement('small');meta.textContent=quality;
    row.append(message,meta);$('conversation').append(row);
    messages.set(id,{row,meta,own});
    if(messages.size>50){const key=messages.keys().next().value;messages.get(key).row.remove();messages.delete(key);}
    $('conversation').scrollTop=$('conversation').scrollHeight;
    return row;
  }
  async function send(ack){
    if(!api.compatible()&&!api.playing())return;
    if(api.playing()){if(!ack)api.stop();return;}
    const text=ack?'✓':$('compose').value.trim();if(!text)return;
    const plan=api.chatPlan(text,ack);
    const row=entry(plan.id,text,true,'…');
    const success=await api.send(plan);
    row.querySelector('small').textContent=success?'↑ '+api.duration(plan):translate('Stopped');
    if(success&&!ack&&$('compose').value.trim()===text)$('compose').value='';
    sync();
  }
  function receive(t){
    const f=t.frame;
    if(t.state!=='verified'||!f||messages.has(t.id)||f.meta.kind!=='text'||f.meta.chat!==1)return;
    if(f.meta.ack){
      const target=messages.get(f.meta.ack);
      if(target?.own)target.meta.textContent='✓✓ '+translate('Verified');
      return;
    }
    const text=new TextDecoder().decode(f.payload);
    if(text.length>120)return;
    const row=entry(t.id,text,false,'↓ '+f.modulation.toUpperCase()+' · CRC-32 ✓ · '+translate('Corrected bytes')+' '+f.corrected);
    row.append(button('Confirm receipt',()=>send(t.id)));
  }
  $('send-chat').onclick=()=>send(null);
  $('chat-reset').onclick=()=>{messages.clear();$('conversation').replaceChildren();};
  $('compose').oninput=sync;
  document.querySelectorAll('[data-mic]').forEach(b=>b.onclick=()=>api.mic());
  function sync(){
    $('tool-status').textContent=api.listening()?$('rx-status').textContent:'';

    for(const b of document.querySelectorAll('[data-mic]')){
      b.disabled=$('listen').disabled;b.textContent=api.listening()?'Stop microphone':'Start microphone';
    }
    $('send-chat').textContent=api.playing()?'Stop':'Transmit';
    $('send-chat').disabled=!api.playing()&&!$('compose').value.trim();
    $('chat-method').textContent=api.compatible()?'BFSK · 300 bit/s':translate('Stop microphone')+' → '+translate('Start microphone');
    if(!api.compatible())$('send-chat').disabled=true;
    $('chat-duration').textContent=$('compose').value?api.duration(api.chatPlan($('compose').value)):'';
  }
  window.addEventListener('signal-lab-locale-change',()=>{trainer.display();sync();});
  new MutationObserver(()=>{$('tool-status').textContent=$('rx-status').textContent;}).observe($('rx-status'),{childList:true,subtree:true,characterData:true});
  new MutationObserver(sync).observe($('listen'),{attributes:true,attributeFilter:['disabled']});
  return {show,sync,receive,updateHeader,leave(){
    trainer.stop();
    $('analyzer').classList.remove('expanded');
    if(document.fullscreenElement===$('analyzer'))document.exitFullscreen().catch(()=>{});
  }};
}
