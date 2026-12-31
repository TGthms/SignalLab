import {Receiver, PROFILES, phaseProfile, customPreambleBytes, packet, modulate} from './codec.mjs?v=1.4.0';

// A repeatable channel lets a learner vary one setting at a time.
export function experiment({text, damage=0, fec=0, rate, method, carrier, noise, gain, echo, cutoff}) {
  const sr = 48000;
  const profile = phaseProfile(PROFILES[rate], method, carrier);
  const bytes = new TextEncoder().encode(text);
  const frame = packet(bytes, {kind:'text'}, {
    fec,id:'0000000000000001', preambleBytes:customPreambleBytes(profile)
  });
  const clean = modulate(frame,profile,sr);
  // Inject a reproducible burst after framing, before channel noise.
  for(let i=0;i<damage;i++)frame[customPreambleBytes(profile)+25+i]^=0x55;
  const channelInput=damage?modulate(frame,profile,sr):clean;
  let seed = 137, low = 0, filtered = 0, corrected=0, decoded = null, rejected = false;
  const alpha = 1 - Math.exp(-2 * Math.PI * cutoff * 1000 / sr);
  const wet = channelInput.map((sample, i) => {
    // Two cascaded RC filters, a single 12 ms reflection and additive noise.
    const value = sample + echo * (channelInput[i - 576] || 0);
    low += alpha * (value - low);
    filtered += alpha * (low - filtered);
    seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0;
    const signal = cutoff === 24 ? value : filtered;
    return Math.min(1, Math.max(-1, signal * gain + noise * (seed / 2147483648 - 1)));
  });
  const receiver = new Receiver(sr, frame => {
    if (frame.protocol === 'custom'&&decoded===null){decoded = new TextDecoder().decode(frame.payload);corrected=frame.corrected;}
  }, null, [profile], null, {onReject:()=>{rejected = true;}});
  for (let n = 0; n < wet.length; n += 2048) receiver.feed(wet.subarray(n, n + 2048));
  const start = damage ? Math.round(sr*(.18+(customPreambleBytes(profile)+25)*8/profile.baud)) : Math.round(.2 * sr);
  return {corrected,clean:clean.subarray(start,start+960), wet:wet.subarray(start,start+960), decoded, rejected};
}

// Hann-windowed radix-2 FFT. Map -90..0 dBFS onto the plot height.
export function spectrum(samples,n=1024) {
  const count = Math.min(samples.length,n);
  const re = new Float32Array(n), im = new Float32Array(n);
  for(let i=0,j=0;i<n;i++){
    if(i<count) re[j]=samples[i]*(.5-.5*Math.cos(2*Math.PI*i/count));
    let bit=n>>1;
    while(j & bit){j^=bit;bit>>=1;}
    j^=bit;
  }
  for(let size=2;size<=n;size*=2){
    for(let k=0;k<size/2;k++){
      const c=Math.cos(-2*Math.PI*k/size),s=Math.sin(-2*Math.PI*k/size);
      for(let a=k;a<n;a+=size){
        const b=a+size/2,x=re[b]*c-im[b]*s,y=re[b]*s+im[b]*c;
        re[b]=re[a]-x;im[b]=im[a]-y;re[a]+=x;im[a]+=y;
      }
    }
  }
  return re.slice(0,n/2).map((v,i)=>Math.max(0,Math.min(1,1+20*Math.log10(4*Math.hypot(v,im[i])/Math.max(count,1))/90)));
}

export function monitor(redraw) {
  const view=document.querySelector('#view'),freeze=document.querySelector('#freeze');
  const axis=document.querySelector('.scope-axis'),canvas=document.querySelector('#scope');
  const labels=document.createElement('div');
  labels.className='scope-axis';labels.hidden=true;axis.after(labels);
  let frozen=false,rows=[],key='',snapshot;
  function resume(){
    frozen=false;freeze.textContent='Freeze';freeze.setAttribute('aria-pressed','false');
  }
  view.onchange=()=>{
    resume();key='';rows=[];
    axis.hidden=view.value!=='wave';labels.hidden=!axis.hidden;
    canvas.setAttribute('aria-label',({wave:'Audio waveform',fft:'Spectrum',history:'Spectrogram'})[view.value]);
    redraw();
  };
  freeze.onclick=()=>{
    if(frozen){resume();redraw();return;}
    frozen=true;freeze.textContent='Resume';freeze.setAttribute('aria-pressed','true');
    snapshot=document.createElement('canvas');snapshot.width=canvas.width;snapshot.height=canvas.height;
    snapshot.getContext('2d').drawImage(canvas,0,0);
  };
  return function paint(g,w,h,samples,sr,targets,source,offset){
    const next=[source,sr,...targets].join('/');
    if(next!==key){rows=[];key=next;if(frozen)resume();}
    if(frozen){g.drawImage(snapshot,0,0,w,h);return true;}
    if(view.value==='wave')return false;
    const history=view.value==='history';
    const scale=sr/2;
    const caption=history?'↓ t':'−90 … 0 dBFS';
    const range=scale/1000+' kHz';
    if(labels.lastChild?.textContent!==range||labels.children[1]?.textContent!==caption){
      labels.replaceChildren(...['0 Hz',caption,range].map(text=>Object.assign(document.createElement('span'),{textContent:text})));
    }
    if(!samples?.length){rows=[];return true;}
    const bins=spectrum(samples.subarray(offset));
    if(history){
      if(source==='preview'){
        rows=[];
        const span=Math.min(samples.length-offset,sr*.5);
        for(let i=0;i<48;i++){
          const at=offset+Math.floor(i*Math.max(0,span-1024)/47);
          rows.push(spectrum(samples.subarray(at)));
        }
      }else{rows.push(bins);if(rows.length>48)rows.shift();}
      for(let i=0;i<rows.length;i++){
        const row=rows[i],y=(48-rows.length+i)*h/48;
        for(let x=0;x<w;x++){
          const a=Math.floor(x/w*row.length),b=Math.ceil((x+1)/w*row.length);
          let peak=0;for(let j=a;j<b;j++)peak=Math.max(peak,row[j]);
          if(peak<.04)continue;
          g.fillStyle='#bcff8c';g.globalAlpha=peak;g.fillRect(x,y,1,Math.ceil(h/48));
        }
      }
      g.globalAlpha=1;
    }else{
      g.beginPath();g.strokeStyle='#c1f794';g.lineWidth=1.3;
      bins.forEach((level,i)=>g.lineTo(i*w/bins.length,h-1-level*(h-2)));g.stroke();
    }
    g.save();g.setLineDash([3,3]);g.strokeStyle='#ffae78';g.beginPath();
    for(const hz of targets){const x=w*hz/scale;g.moveTo(x,0);g.lineTo(x,h);}
    g.stroke();g.restore();return true;
  };
}
