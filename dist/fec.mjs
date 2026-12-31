import {GenericGF,ReedSolomonEncoder,ReedSolomonDecoder} from './rs.js';
const field=GenericGF.QR_CODE_FIELD_256();
const encoder=new ReedSolomonEncoder(field),decoder=new ReedSolomonDecoder(field);
const parity=version=>version===4?32:version===3?8:0;
export function wireSize(length,version){
  const n=parity(version);
  return length+Math.ceil(length/(255-n))*n;
}
export function protect(data,start,n){
  const result=new Uint8Array(start+wireSize(data.length-start,data[start-21]));
  result.set(data.subarray(0,start));
  for(let at=start,out=start;at<data.length;at+=255-n,out+=255){
    const chunk=data.subarray(at,at+255-n);
    const block=new Int32Array(chunk.length+n);
    block.set(chunk);encoder.encode(block,n);result.set(block,out);
  }
  return result;
}
export function repair(bytes){
  const n=parity(bytes[0]),data=new Uint8Array(bytes.length-Math.ceil((bytes.length-21)/255)*n);
  data.set(bytes.subarray(0,21));
  let corrected=0;
  for(let at=21,out=21;at<bytes.length;at+=255,out+=255-n){
    const block=Int32Array.from(bytes.subarray(at,at+255));
    decoder.decode(block,n);
    for(let i=0;i<block.length;i++)if(block[i]!==bytes[at+i])corrected++;
    data.set(block.subarray(0,block.length-n),out);
  }
  return {data,corrected};
}
