import {experiment} from './instruments.mjs';
self.onmessage=({data})=>{
  const {clean,wet,corrected,decoded,rejected}=experiment(data);
  self.postMessage({clean:clean.slice(),wet:wet.slice(),corrected,decoded,rejected});
};
