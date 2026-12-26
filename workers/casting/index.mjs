import { EmailMessage } from 'cloudflare:email';
import { handle, DESTINATION } from './core.mjs';
import { handleLecture, purge } from './lecture.mjs';
export default {
 scheduled(event,env,ctx){ctx.waitUntil(purge(env.LECTURE_DB));},
 fetch(request,env,ctx){
 const route=new URL(request.url).pathname==='/lecture'?handleLecture:handle;
 return route(request,env,{
 waitUntil:task=>ctx.waitUntil(task),
 async verify(secret,response){
  const result=await fetch('https://challenges.cloudflare.com/turnstile/v0/siteverify',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({secret,response}),signal:AbortSignal.timeout(10000)});
  if(!result.ok)throw new Error('Verification unavailable');
  return result.json();
 },
 send(raw){return env.CASTING_EMAIL.send(new EmailMessage('casting@dra9oncinema.com',DESTINATION,raw));}
});}};
