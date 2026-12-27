import player from './index.mjs';
import packs from './packs.mjs';
import {ingest} from './ingest.mjs';

const lookup=new Map();
for(const [track,groups] of Object.entries(packs)){
 let i=0;
 for(const [hash,,sizes] of groups){
  let offset=0;
  for(const size of sizes){
   const name=i===0?'index.m3u8':i===1?'init.mp4':String(i-2).padStart(5,'0')+'.m4s';
   lookup.set(track+'/'+name,{hash,offset,size});
   offset+=size;i++;
  }
 }
}
function binding(kv){
 return {
  head(key){return lookup.has(key)},
  async get(key,opts){
   const ref=lookup.get(key);
   if(!ref)return null;
   const {hash,offset,size}=ref;
   const buf=await kv.get('audio:'+hash,{type:'arrayBuffer',cacheTtl:3600});
   if(!buf||buf.byteLength<offset+size)return null;
   const file={size,body:new Uint8Array(buf,offset,size),text:async()=>new TextDecoder().decode(new Uint8Array(buf,offset,size))};
   const range=opts?.range?.get('range');
   if(range){
    const [a,b]=range.slice(6).split('-');
    const start=Number(a),end=b===''?size-1:Math.min(Number(b),size-1);
    if(start>end||!Number.isSafeInteger(start))throw new RangeError(String(size));
    file.body=file.body.subarray(start,end+1);
    file.range={offset:start,length:file.body.length};
   }
   return file;
  }
 };
}
export default {
 async fetch(req,env){
  const url=new URL(req.url);
  if(url.origin!==env.ORIGIN||!env.HLS||!env.SIGNING_KEY)return new Response(null,{status:403});
  if(url.pathname.startsWith('/ost-stream/ingest'))return ingest(req,env);
  try{
   return await player.fetch(req,{ORIGIN:env.ORIGIN,SIGNING_KEY:env.SIGNING_KEY,AUDIO:binding(env.HLS)});
  }catch(err){
   if(err instanceof RangeError && /^\d+$/.test(err.message))return new Response(null,{status:416,headers:{'Content-Range':'bytes */'+err.message,'Cache-Control':'no-store'}});
   return new Response(null,{status:503,headers:{'Cache-Control':'no-store'}});
  }
 }
};
