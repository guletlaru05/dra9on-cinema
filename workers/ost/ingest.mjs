// Temporary, content-addressed import. Only the exact approved fragments can be written.
import packs from './packs.mjs';
const parts=Object.values(packs).flat().map(([id,start,lengths])=>[id,start,lengths.reduce((a,b)=>a+b,0)]);
const total=parts.reduce((n,p)=>n+p[2],0);
const base='/ost-stream/ingest';
const reply=(body='',status=200,type='text/plain')=>new Response(body,{status,headers:{
 'Content-Type':type+'; charset=utf-8','X-Content-Type-Options':'nosniff','Cache-Control':'private, no-store','X-Robots-Tag':'noindex',
 'Content-Security-Policy':"default-src 'none'; connect-src 'self'; script-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'"
}});
const page='<!doctype html><html lang="ko"><meta charset="utf-8"><title>OST · DRA9ON CINEMA</title><h1>OST 비공개 전송</h1><p>선별한 40곡의 스트리밍 조각만 저장합니다.</p><input type="file" id="f" accept=".bin"><button id="send" disabled>검증 후 전송</button><p id="status" role="status">확인 중</p><script src="'+base+'/app.js"></script></html>';
const js=String.raw`
const button=document.getElementById('send'),msg=document.getElementById('status'),input=document.getElementById('f');
async function state(){
 const r=await fetch('/ost-stream/ingest/state',{cache:'no-store'});
 if(!r.ok)throw Error('상태 확인 실패 '+r.status);
 return r.json();
}
function show(s){msg.textContent='저장 확인 '+s.count+' / '+s.parts+'개'}
state().then(show).catch(e=>msg.textContent=e.message);
input.onchange=()=>{button.disabled=!input.files.length};
button.onclick=async()=>{
 button.disabled=true;input.disabled=true;
 try{
  const file=input.files[0],s=await state();
  if(!file||file.size!==s.total)throw Error('파일 크기 불일치');
  let done=s.count,bad=0;
  const pending=s.missing;
  const processNext=async()=>{
   while(pending.length){
    const [i,start,length,hash]=pending.shift();
    const buf=await file.slice(start,start+length).arrayBuffer();
    const digest=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',buf)),v=>v.toString(16).padStart(2,'0')).join('');
    if(digest!==hash){bad++;pending.length=0;return}
    let ok=false;
    for(let j=0;j<3;j++){
     try{
      const r=await fetch('/ost-stream/ingest/part/'+i,{method:'POST',body:buf,headers:{'Content-Type':'application/octet-stream'}});
      if(r.ok){ok=true;break}
      if(r.status>=400&&r.status<500&&r.status!==429)break;
     }catch{}
     await new Promise(resolve=>setTimeout(resolve,1800*(1+j)));
    }
    if(ok)done++;else bad++;
    if(bad>=3)pending.length=0;
    msg.textContent='전송 '+done+' / '+s.parts+'개 · 실패 '+bad+'개';
   }
  };
  await Promise.all(Array.from({length:5},processNext));
  show(await state());
 }catch(e){msg.textContent=e.message}finally{button.disabled=false;input.disabled=false}
};
`;
export async function ingest(req,env){
 const p=new URL(req.url).pathname,h=req.headers;
 if(req.method==='GET'&&p===base)return reply(page,200,'text/html');
 if(req.method==='GET'&&p===base+'/app.js')return reply(js,200,'text/javascript');
 if(h.get('Sec-Fetch-Site')!=='same-origin')return reply('',403);
 if(req.method==='GET'&&p===base+'/state'){
  const list=await env.HLS.list({prefix:'audio:',limit:1000});
  const have=new Set(list.keys.map(k=>k.name));
  const missing=parts.flatMap(([hash,start,n],i)=>have.has('audio:'+hash)?[]:[[i,start,n,hash]]);
  return reply(JSON.stringify({count:parts.length-missing.length,missing,total,parts:parts.length}),200,'application/json');
 }
 const m=/^\/ost-stream\/ingest\/part\/(\d{1,3})$/.exec(p);
 if(!m||!parts[+m[1]]||req.method!=='POST'||h.get('Origin')!==env.ORIGIN||h.get('Content-Type')!=='application/octet-stream')return reply('',403);
 const [hash,,n]=parts[+m[1]];
 if(+h.get('content-length')!==n)return reply('',400);
 const body=await req.arrayBuffer();
 const digest=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',body)),v=>v.toString(16).padStart(2,'0')).join('');
 if(digest!==hash)return reply('',403);
 // A key can only ever map to its approved bytes.
 if(!await env.HLS.get('audio:'+hash,'arrayBuffer'))await env.HLS.put('audio:'+hash,body);
 return reply('OK');
}
