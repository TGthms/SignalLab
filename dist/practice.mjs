import {MORSE,morseSignal} from './morse.mjs?v=0.2.5';
const $=id=>document.getElementById(id);
export function practice({active,audio,read,write,format}){
  const key=$('key'),letters='ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789';
  let target='',typed='',started=0,press=null,timeout,osc,source,owner,serial=0;
  const stats=read('practice')||{total:0,correct:0};
  $('save-score').checked=!!read('practice');
  const unit=()=>1200/Number($('key-speed').value);
  function display(){
    $('key-rate').textContent=format(+$('key-speed').value)+' WPM';
    $('gap').textContent=format(Math.round(unit()*$('spacing').value))+' ms';
    $('score').textContent=stats.correct+' / '+stats.total+(stats.total?' · '+format(Math.round(100*stats.correct/stats.total))+'%':'');
  }
  function persist(){write('practice',$('save-score').checked?stats:null);display();}
  function stop(){
    serial++;clearTimeout(timeout);
    osc?.stop();osc=null;source?.stop();source=null;owner=null;press=null;
    key.classList.remove('down');
  }
  function next(){
    const blind=$('blind').checked;
    key.hidden=$('directions').hidden=blind;
    $('answers').hidden=!blind;

    stop();typed='';
    let candidate;
    do candidate=letters[Math.floor(Math.random()*letters.length)];while(candidate===target);
    target=candidate;$('letter').textContent=blind?'?':target;
    if(blind){
      const choices=new Set([target]);
      while(choices.size<4)choices.add(letters[Math.floor(Math.random()*letters.length)]);
      const options=[...choices];
      for(let i=options.length-1;i>0;i--){
        const j=Math.floor(Math.random()*(i+1));[options[i],options[j]]=[options[j],options[i]];
      }
      $('answers').replaceChildren(...options.map(letter=>{
        const b=document.createElement('button');b.textContent=letter;b.className='secondary';
        b.onclick=()=>{
          $('reaction').textContent=format(Math.round(performance.now()-started))+' ms';
          typed=MORSE[letter];grade();$('letter').textContent=target;
          for(const choice of $('answers').children)choice.disabled=true;
          $('new-letter').focus({preventScroll:true});
        };
        return b;
      }));
    }
    $('pattern').textContent='· −';$('reaction').textContent='—';started=performance.now();display();
  }
  function grade(){
    const correct=typed===MORSE[target];
    stats.total++;if(correct)stats.correct++;
    $('pattern').textContent=(correct?'✓ ':'× ')+typed+'   /   '+target+' '+MORSE[target];
    persist();typed='';started=performance.now();
  }
  async function down(id){
    if(!active()||owner!==null)return;
    clearTimeout(timeout);source?.stop();source=null;
    owner=id;press=performance.now();const ticket=++serial;
    if(!typed)$('reaction').textContent=format(Math.round(press-started))+' ms';
    key.classList.add('down');
    try{
      const c=await audio();
      if(ticket!==serial||owner===null||!active())return;
      osc=c.createOscillator();osc.frequency.value=700;
      const gain=c.createGain();gain.gain.value=.06;
      osc.connect(gain);gain.connect(c.destination);osc.start();osc.stop(c.currentTime+3);
    }catch{ /* visual keying works without an audio device */ }
  }
  function up(id){
    if(owner!==id)return;
    const elapsed=performance.now()-press;
    stop();typed+=elapsed<2*unit()?'.':'-';
    $('pattern').textContent=typed;
    timeout=setTimeout(grade,unit()*$('spacing').value);
  }
  key.onpointerdown=e=>{
    if(!e.isPrimary||e.button!==0)return;
    e.preventDefault();key.focus({preventScroll:true});key.setPointerCapture(e.pointerId);down(e.pointerId);
  };
  key.onpointerup=e=>up(e.pointerId);
  key.onpointercancel=key.onlostpointercapture=e=>{if(owner===e.pointerId)stop();};
  key.oncontextmenu=e=>e.preventDefault();
  window.addEventListener('keydown',e=>{
    if($('blind').checked||!active()||e.code!=='Space'||e.metaKey||e.ctrlKey||e.altKey)return;
    if(e.target!==key&&e.target.closest('input,textarea,button,select,summary,a,[contenteditable]'))return;
    e.preventDefault();if(!e.repeat)down('Space');
  });
  window.addEventListener('keyup',e=>{if(e.code==='Space')up('Space');});
  window.addEventListener('blur',stop);
  document.addEventListener('visibilitychange',()=>{if(document.hidden)stop();});
  $('blind').onchange=$('new-letter').onclick=()=>{
    next();if($('blind').checked)$('hear').click();else key.focus({preventScroll:true});
  };
  $('hear').onclick=async()=>{
    stop();const ticket=serial;
    try{
      const c=await audio();if(ticket!==serial||!active())return;
      const {samples}=morseSignal(target,+$('key-speed').value,c.sampleRate);
      const buffer=c.createBuffer(1,samples.length,c.sampleRate);
      buffer.copyToChannel(samples.map(x=>x*.15),0);
      source=c.createBufferSource();source.buffer=buffer;source.connect(c.destination);source.start();
    }catch{$('pattern').textContent='Unavailable';}
    if($('blind').checked){started=performance.now();$('answers').firstElementChild?.focus({preventScroll:true});}
    else key.focus({preventScroll:true});
  };
  $('key-speed').oninput=$('spacing').oninput=display;
  $('save-score').onchange=persist;
  $('reset-score').onclick=()=>{stats.total=stats.correct=0;persist();next();};
  return {stop,next,display};
}
