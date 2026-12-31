import assert from 'node:assert/strict';
import {experiment,spectrum} from '../dist/instruments.mjs';

for(const carrier of [1200,20500]){
  const sample=Float32Array.from({length:1024},(_,i)=>Math.sin(2*Math.PI*carrier*i/48000));
  const bins=spectrum(sample);
  assert.ok(Math.abs(bins.indexOf(Math.max(...bins))*48000/1024-carrier)<24);
}
assert.ok(spectrum(new Float32Array(1024)).every(x=>x===0));
for(const method of ['bfsk','dbpsk','dqpsk']){
  const settings={method,rate:'balanced',carrier:20500,noise:.08,gain:.85,echo:0,cutoff:24,text:'你好'};
  assert.equal(experiment(settings).decoded,settings.text);
  assert.equal(experiment({...settings,gain:0}).decoded,null);
  assert.equal(experiment({...settings,cutoff:0}).decoded,null);
}
