import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import packs from './packs.mjs';
const origin='https://dra9oncinema.com';
const tracks=JSON.parse(await readFile(new URL('../../ost-catalog.json',import.meta.url)));
const run=async(path,options={})=>{
 const url=new URL(path,origin);
 assert.equal(url.origin,origin);
 assert(url.pathname.startsWith('/ost-stream/'));
 return fetch(url,{...options,headers:{'Sec-Fetch-Site':'same-origin',Referer:origin+'/ost/',...options.headers},redirect:'error',signal:AbortSignal.timeout(12000)});
};
async function verify({id}){
 const session=await run('/ost-stream/'+id+'/session',{method:'POST',headers:{Origin:origin,'X-OST-Player':'1'}});
 if(session.headers.get('cf-mitigated')==='challenge')throw new Error('Cloudflare challenge');
 if(session.status===429)throw new Error('Rate limited');
 if(session.status!==200&&id===tracks[0].id) console.warn('session response',session.status,session.headers.get('cf-mitigated'),session.headers.get('content-type'),session.headers.get('cross-origin-resource-policy'));
 assert.equal(session.status,200,'session '+session.status);
 const cookie=(session.headers.get('set-cookie')||'').split(';')[0];
 assert(cookie.startsWith('__Host-d9ost='));
 const {manifest,ttl}=await session.json();
 assert.equal(ttl,600);
 const playlist=await run(manifest,{headers:{cookie}});
 assert.equal(playlist.status,200,'playlist '+playlist.status);
 const paths=(await playlist.text()).match(/\/ost-stream\/[^\s"]+/g)||[];
 const sizes=packs[id].flatMap(row=>row[2]).slice(1);
 assert.equal(paths.length,sizes.length);
 for(const i of [0,1,paths.length-1]){
  const head=await run(paths[i],{method:'HEAD',headers:{cookie}});
  assert.equal(head.status,200,'media '+head.status);
  assert.equal(+head.headers.get('content-length'),sizes[i]);
 }
 if(id===tracks[0].id){
  assert.equal((await run(paths[1],{method:'HEAD'})).status,403);
  assert.equal((await run(paths[1],{method:'HEAD',headers:{cookie,Origin:'https://example.org'}})).status,403);
  assert.equal((await run('/ost-stream/'+id+'/00000.m4s',{method:'HEAD'})).status,403);
  assert.equal((await run(paths[1],{method:'HEAD',headers:{cookie,Range:'bytes=0-19'}})).status,206);
  assert.equal((await run('/ost-stream/ingest')).status,404);
 }
}
const queue=[...tracks],failed=[];
async function next(){
 while(queue.length){
  const t=queue.shift();
  for(let attempt=0;attempt<3;attempt++){
   try {await verify(t);break}
   catch(e){
    if(['Cloudflare challenge','Rate limited'].includes(e.message))throw e;
    if(attempt===2){failed.push(t.id);console.error(t.id,'failed',e.name,Number.isInteger(e.actual)?e.actual:'check',e.stack?.match(/verify-live\.mjs:(\d+)/)?.[1]||'unknown');break}
    await new Promise(resolve=>setTimeout(resolve,3500));
   }
  }
 }
}
await Promise.all(Array.from({length:4},next));
console.log('Verified signed OST streams',tracks.length-failed.length,'of',tracks.length);
if(failed.length)process.exitCode=1;
