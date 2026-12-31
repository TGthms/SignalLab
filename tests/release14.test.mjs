import assert from 'node:assert/strict';
import {packet,PROFILES,phaseProfile,Receiver,modulate,customPreambleBytes} from '../dist/codec.mjs';
import {createCustomStream} from '../dist/custom-stream.mjs';
import {customDuration} from '../dist/signal-plan.mjs';
import {lessonSignal} from '../dist/lesson-signal.mjs';
const payload=Uint8Array.from({length:460},(_,i)=>i&255);
const meta={kind:'file'},id='1234567890abcdef';
for(const fec of [8,32])for(const method of ['bfsk','dbpsk','dqpsk','ook','4fsk']){
  const sr=12000;
  const p={...phaseProfile(PROFILES.fast,method),fec};
  const preambleBytes=customPreambleBytes(p);
  const data=packet(payload,meta,{preambleBytes,fec,id});
  const stream=createCustomStream(payload,meta,p,1,id,sr);
  assert.deepEqual(stream.read(stream.length),modulate(data,p,sr));
  assert.ok(Math.abs(customDuration(payload,meta,p,1)-stream.duration)<1/sr);
  const receive=()=>{
    let frame;
    const receiver=new Receiver(sr,f=>frame=f,null,[p]);
    const pcm=modulate(data,p,sr);
    for(let at=0;at<pcm.length;at+=1537)receiver.feed(pcm.subarray(at,at+1537));
    return frame;
  };
  for(let i=0;i<fec/2;i++)data[preambleBytes+25+i]^=0x6b;
  const frame=receive();
  assert.deepEqual(frame?.payload,payload,method);
  assert.equal(frame.corrected,fec/2);
  data[preambleBytes+25+fec/2]^=1;
  assert.equal(receive(),undefined);
}
for(const mode of ['ook','4fsk','8fsk','css','manchester','qam']){
  const a=lessonSignal('10101010',mode);
  assert(a.samples.every(Number.isFinite));assert.notDeepEqual(a.samples,lessonSignal('11100111',mode).samples);
}
const events=[];
globalThis.self={postMessage:e=>events.push(e)};
await import('../dist/receive-worker.mjs');
const feed=data=>self.onmessage({data:{job:1,...data}});
feed({type:'init',sr:48000,modulation:'auto',rate:'auto'});
let elapsed=0;const start=performance.now();
for(const [i,[method,carrier]] of [['bfsk'],['dbpsk',1800],['dqpsk',1800],['dbpsk',20500],['dqpsk',20500],['ook'],['4fsk']].entries()){
  const profile=phaseProfile(PROFILES.balanced,method,carrier);
  const stream=createCustomStream(new TextEncoder().encode(method),{kind:'text'},profile,1,String(i).padStart(16,'0'));
  while(!stream.done)feed({type:'audio',samples:stream.read(2048)});
  elapsed+=stream.duration;
}
feed({type:'finish'});
const results=events.filter(e=>e.transfer?.state==='verified');
assert.equal(results.length,7,results.map(e=>e.transfer.frame.modulation).join(','));
console.log('Verified seven sequential auto signals, processing ms per audio second',Math.round((performance.now()-start)/elapsed));
