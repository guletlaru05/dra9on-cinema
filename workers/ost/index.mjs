// Dedicated same-origin route: /ost-stream/* . No public R2 domain.
const enc=new TextEncoder(),cookieName='__Host-d9ost';
const hex=a=>Array.from(new Uint8Array(a),n=>n.toString(16).padStart(2,'0')).join('');
const reply=(body,status=200,headers={})=>new Response(body,{status,headers:{
 'Cache-Control':'private, no-store','Cross-Origin-Resource-Policy':'same-origin',
 'X-Content-Type-Options':'nosniff','Referrer-Policy':'no-referrer',...headers}});
const deny=()=>reply('Forbidden',403);
const lifetime=600;
const validFile=/^(?:index\.m3u8|init\.mp4|\d{5}\.m4s)$/;
// The edge sets CF-Connecting-IP. Only use it for the broader shared-network
// budget. Switching from Wi-Fi to cellular must not invalidate a signed URL.
async function limited(request,limits,key,sid,session,now){
 const addr=request.headers.get('CF-Connecting-IP');
 const bucket=session?'STARTS':'MEDIA';
 const budgets=[['NETWORK_'+bucket,addr]];
 if(session)budgets.push(['BURST',sid]);
 budgets.push([bucket,sid]);
 for(const [label,value] of budgets){
  if(!value||!limits?.[label])continue;
  const id=hex(await crypto.subtle.sign('HMAC',key,enc.encode(['budget',label,Math.floor(now/86400),value].join(':'))));
  const {success}=await limits[label].limit({key:id});
  if(!success){
   console.warn({event:'ost_throttled',bucket:label});
   return reply('Too Many Requests',429,{'Retry-After':'60'});
  }
 }
}
export default {async fetch(request,env){
 const u=new URL(request.url),h=request.headers;
 if(!env.SIGNING_KEY||env.SIGNING_KEY.length<32||!env.ORIGIN||!env.AUDIO)return reply('Unavailable',503);
 if(u.origin!==env.ORIGIN||h.get('Origin')&&h.get('Origin')!==env.ORIGIN||
  h.get('Sec-Fetch-Site')&&h.get('Sec-Fetch-Site')!=='same-origin')return deny();
 if(h.get('Sec-Fetch-Mode')==='navigate'||['document','iframe','object','embed'].includes(h.get('Sec-Fetch-Dest')))return deny();
 if(h.get('Referer')&&!h.get('Referer').startsWith(env.ORIGIN+'/'))return deny();
 const route=/^\/ost-stream\/([a-z0-9-]{1,64})\/([a-z0-9.]+)$/.exec(u.pathname);
 if(!route)return reply('',404);
 const [,id,file]=route;
 let sid=h.get('Cookie')?.match(/(?:^|;\s*)__Host-d9ost=([a-f0-9]{48})(?:;|$)/)?.[1];
 const now=Math.floor(Date.now()/1000);
 const key=await crypto.subtle.importKey('raw',enc.encode(env.SIGNING_KEY),{name:'HMAC',hash:'SHA-256'},false,['sign','verify']);
 const payload=(name,exp)=>enc.encode([sid,id,name,exp].join('/'));
 async function url(name,exp){
  const sig=hex(await crypto.subtle.sign('HMAC',key,payload(name,exp)));
  return '/ost-stream/'+id+'/'+name+'?exp='+exp+'&sig='+sig;
 }
 if(file==='session'){
  if(request.method!=='POST'||h.get('Origin')!==u.origin||h.get('X-OST-Player')!=='1')return deny();
  const refusal=await limited(request,env.limits,key,sid,true,now);
  if(refusal)return refusal;
  if(!await env.AUDIO.head(id+'/index.m3u8'))return reply('',404);
  sid??=hex(crypto.getRandomValues(new Uint8Array(24)));
  const exp=now+lifetime;
  return reply(JSON.stringify({manifest:await url('index.m3u8',exp),exp,ttl:lifetime}),200,{
    'Content-Type':'application/json','Set-Cookie':cookieName+'='+sid+'; Secure; HttpOnly; SameSite=Strict; Path=/; Max-Age=7200'});
 }
 const exp=Number(u.searchParams.get('exp')),sig=u.searchParams.get('sig')||'';
 if(!sid||!validFile.test(file)||!['GET','HEAD'].includes(request.method)||!Number.isSafeInteger(exp)||exp<=now||exp>now+lifetime||!/^[a-f0-9]{64}$/.test(sig))return deny();
 if(!await crypto.subtle.verify('HMAC',key,Uint8Array.from(sig.match(/../g),b=>parseInt(b,16)),payload(file,exp)))return deny();
 const manifest=file==='index.m3u8';
 const range=h.get('range');
 if(range&&!/^bytes=\d+-\d*$/.test(range))return reply('',416);
 const refusal=await limited(request,env.limits,key,sid,false,now);
 if(refusal)return refusal;
 const obj=await env.AUDIO.get(id+'/'+file,range&&!manifest?{range:h}:undefined);
 if(!obj)return reply('',404);
 if(manifest){
  const lines=(await obj.text()).trim().split(/\r?\n/);
  const signed=await Promise.all(lines.map(async l=>{
   if(l==='#EXT-X-MAP:URI="init.mp4"')return '#EXT-X-MAP:URI="'+await url('init.mp4',exp)+'"';
   if(/^\d{5}\.m4s$/.test(l))return url(l,exp);
   if(l.startsWith('#')&&!l.includes('URI='))return l;
   throw new Error('Unexpected playlist entry');
  }));
  return reply(request.method==='HEAD'?null:signed.join('\n')+'\n',200,{'Content-Type':'application/vnd.apple.mpegurl'});
 }
 const headers={'Content-Type':'audio/mp4','Accept-Ranges':'bytes','Content-Length':String(obj.size)};
 if(obj.range){
  const {offset,length}=obj.range;
  headers['Content-Range']='bytes '+offset+'-'+(offset+length-1)+'/'+obj.size;
  headers['Content-Length']=String(length);
 }
 return reply(request.method==='HEAD'?null:obj.body,obj.range?206:200,headers);
}};
