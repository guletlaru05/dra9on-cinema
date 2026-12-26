import { test } from 'node:test';
import assert from 'node:assert/strict';
import { DatabaseSync } from 'node:sqlite';
import { readFileSync } from 'node:fs';
import { handleLecture, purge } from './lecture.mjs';
import { ORIGIN, DESTINATION } from './core.mjs';

function setup() {
  const db = new DatabaseSync(':memory:');
  db.exec(readFileSync(new URL('./lecture.sql',import.meta.url),'utf8'));
  const results = () => db.prepare('SELECT * FROM lecture_inquiries').all();
  const storage = { prepare(sql) {return { bind(...args){return {
    run(){return {success:true,meta:db.prepare(sql).run(...args)};}
  };} };} };
  const env = { LECTURE_DB:storage, TURNSTILE_SECRET:'local', INQUIRY_LIMITER:{limit:async()=>({success:true})} };
  const mails=[];
  const deps = {now:()=>new Date('2026-12-26T02:40:00Z'),
    verify:async()=>({success:true,action:'lecture',hostname:'dra9oncinema.com'}),
    send:async raw=>{assert.equal(results()[0].mail_status,'pending');mails.push(raw);}};
  const data = { name:'테스트',email:'test@example.invalid',topic:'첫 줄\n둘째 줄',
    requestId:crypto.randomUUID(),token:'test-only',consent:true };
  const run=(extra={},method='POST',origin=ORIGIN)=>handleLecture(new Request('https://worker.invalid/lecture',{
    method,headers:{'Origin':origin,'Content-Type':'application/json'},
    body:method==='POST'?JSON.stringify({...data,...extra}):undefined
  }),env,deps);
  return {db,storage,env,deps,mails,run,results};
}
function decode(raw) {
  assert.ok(raw.includes('To: '+DESTINATION+'\r\nReply-To: test@example.invalid\r\n'));
  const [headers,body]=raw.split('\r\n\r\n');
  const title = headers.replace(/\r\n /g,'').split('Subject: ')[1].split('\r\n')[0]
    .replace(/=\?UTF-8\?B\?([^?]+)\?=/g,(_,b)=>Buffer.from(b,'base64').toString());
  return [title,Buffer.from(body,'base64').toString()];
}
test('fields, sender, folded Korean subject and duplicate retry',async()=>{
  const {run,mails,results}=setup();
  const organization='드라마 제작 교육센터'.repeat(4);
  const extra={organization,attendees:'32',duration:'120분',schedule:'봄'};
  let r=await run(extra);
  assert.deepEqual(await r.json(),{ok:true});
  assert.equal((await run(extra)).status,200);
  assert.equal(mails.length,1);assert.equal(results().length,1);
  const [title,body]=decode(mails[0]);
  assert.equal(title,'[강의 문의] '+organization+' / 테스트');
  for (const text of [organization,'32명','120분','봄','테스트','test@example.invalid','첫 줄\r\n둘째 줄','동의함']) assert.ok(body.includes(text));
  assert.equal(results()[0].mail_status,'sent');
  assert.ok(!JSON.stringify(results()).includes('test-only'));
});
test('optional fields can be omitted',async()=>{
  const {run,mails}=setup();
  assert.equal((await run()).status,200);
  assert.equal(decode(mails[0])[0],'[강의 문의] 테스트');
});
test('mail failure leaves row, one calendar year retention',async()=>{
  const {run,deps,storage,results}=setup();
  deps.send=async()=>{throw Error('offline')};
  assert.equal((await run()).status,200);
  assert.equal(results()[0].mail_status,'failed');
  await purge(storage,new Date('2027-12-26T02:39:59Z'));assert.equal(results().length,1);
  await purge(storage,new Date('2027-12-26T02:40:00Z'));assert.equal(results().length,0);
});
test('no public reading, invalid input or unverified challenges',async()=>{
  const {run,deps,results,mails,env}=setup();
  assert.equal((await run({},'GET')).status,405);
  assert.equal((await run({},'POST','https://example.invalid')).status,403);
  assert.equal((await run({},'OPTIONS')).status,204);
  for (const extra of [{website:'x'},{name:' '},{topic:' '},{consent:false},{email:''},{email:'a@b.c\r\nCc: x@example.com'},{attendees:'0'},{topic:'a'.repeat(4001)},{token:''}]) {
    assert.equal((await run(extra)).status,400);
  }
  for (const check of [{action:'casting'},{hostname:'example.invalid'},{success:false}]) {
    deps.verify=async()=>({success:true,action:'lecture',hostname:'dra9oncinema.com',...check});
    assert.equal((await run()).status,403);
  }
  env.INQUIRY_LIMITER.limit=async()=>({success:false});
  assert.equal((await run()).status,429);
  assert.equal(results().length,0);assert.equal(mails.length,0);
});
test('a failed insert never sends or claims success',async()=>{
  const {run,env,mails}=setup();env.LECTURE_DB.prepare=()=>{throw Error('offline')};
  assert.equal((await run()).status,503);assert.equal(mails.length,0);
});
