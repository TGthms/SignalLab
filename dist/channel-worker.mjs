import {experiment} from './instruments.mjs';
self.onmessage=({data})=>{
  const {clean,wet,decoded,rejected}=experiment(data);
  self.postMessage({clean:clean.slice(),wet:wet.slice(),decoded,rejected});
};
