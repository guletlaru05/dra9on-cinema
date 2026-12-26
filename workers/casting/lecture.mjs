import { ORIGIN, DESTINATION, encodedSubject, b64 } from './core.mjs';

const MAX_BYTES = 24000;
const limits = { name:80, email:254, organization:120, schedule:120, duration:80, topic:4000 };
export function validateLecture(data) {
  if (!data || data.website || data.consent !== true ||
      typeof data.token !== 'string' || !data.token.trim() || data.token.length > 2048 ||
      typeof data.requestId !== 'string' ||
      !/^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/i.test(data.requestId)) return null;
  const fields = {};
  for (const [key, max] of Object.entries(limits)) {
    const raw = data[key] ?? '';
    if (typeof raw !== 'string' || raw.length > max || /[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]/.test(raw) ||
        (key !== 'topic' && /[\r\n\t\u2028\u2029]/.test(raw))) return null;
    fields[key] = raw.trim();
  }
  if (!fields.name || !fields.topic ||
      !/^[A-Za-z0-9.!#$%&'*+/=?^_{}|~-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+$/.test(fields.email)) return null;
  const count = data.attendees ?? '';
  if (typeof count !== 'string' || (count && !/^[1-9]\d{0,5}$/.test(count))) return null;
  fields.attendees = count ? Number(count) : null;
  return fields;
}

export function message(fields, id, now) {
  const f = fields;
  const subject = '[강의 문의] ' + (f.organization ? f.organization + ' / ' : '') + f.name;
  const body = ['이름: '+f.name, '이메일: '+f.email, '소속: '+(f.organization || '미입력'),
    '인원: '+(f.attendees ? f.attendees+'명' : '미입력'), '희망 일정: '+(f.schedule || '미입력'),
    '강의 시간: '+(f.duration || '미입력'), '개인정보 수집·이용 동의: 동의함',
    '접수 번호: '+id, '', '원하는 주제', f.topic.replace(/\r\n?|\n/g, '\r\n')].join('\r\n');
  return ['From: DRA9ON CINEMA <casting@dra9oncinema.com>', 'To: '+DESTINATION,
    'Reply-To: '+f.email, 'Subject: '+encodedSubject(subject), 'MIME-Version: 1.0',
    'Content-Type: text/plain; charset=UTF-8','Content-Transfer-Encoding: base64',
    'Message-ID: <'+id+'@dra9oncinema.com>', 'Date: '+now.toUTCString(), '',
    b64(body).match(/.{1,76}/g).join('\r\n')].join('\r\n');
}

export function purge(db, now = new Date()) {
  return db.prepare('DELETE FROM lecture_inquiries WHERE expires_at <= ?').bind(now.toISOString()).run();
}

async function readBody(request) {
  const reader = request.body?.getReader();
  if (!reader) return null;
  let size = 0, text = '';
  const decoder = new TextDecoder('utf-8',{fatal:true});
  for (;;) {
    const {value,done} = await reader.read();
    if (done) return JSON.parse(text + decoder.decode());
    size += value.byteLength;
    if (size > MAX_BYTES) { await reader.cancel(); return null; }
    text += decoder.decode(value,{stream:true});
  }
}

export async function handleLecture(request, env, deps) {
  const headers = {'Cache-Control':'no-store','Vary':'Origin','X-Content-Type-Options':'nosniff'};
  const reply = status => Response.json({ok:status === 200},{status,headers});
  if (new URL(request.url).pathname !== '/lecture') return reply(404);
  if (request.headers.get('Origin') !== ORIGIN) return reply(403);
  Object.assign(headers, {'Access-Control-Allow-Origin':ORIGIN,'Access-Control-Allow-Methods':'POST, OPTIONS',
    'Access-Control-Allow-Headers':'Content-Type','Access-Control-Max-Age':'600'});
  if (request.method === 'OPTIONS') return new Response(null,{status:204,headers});
  if (request.method !== 'POST') return reply(405);
  if (!env.TURNSTILE_SECRET || !env.INQUIRY_LIMITER || !env.LECTURE_DB) return reply(503);
  if (!/^application\/json(?:\s*;|$)/i.test(request.headers.get('Content-Type') || '')) return reply(415);
  if (Number(request.headers.get('Content-Length')) > MAX_BYTES) return reply(413);
  try {
    const hour = Math.floor(Date.now()/3600000);
    const digest = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(hour+':'+(request.headers.get('CF-Connecting-IP')||'unknown')));
    if (!(await env.INQUIRY_LIMITER.limit({key:'lecture-'+btoa(String.fromCharCode(...new Uint8Array(digest)))})).success) return reply(429);
    const data = await readBody(request).catch(()=>null);
    const f = validateLecture(data);
    if (!f) return reply(400);
    const check = await deps.verify(env.TURNSTILE_SECRET,data.token);
    if (!check?.success || check.hostname !== 'dra9oncinema.com' || check.action !== 'lecture') return reply(403);
    const now = deps.now?.() ?? new Date();
    const expires = new Date(now);
    expires.setUTCFullYear(now.getUTCFullYear()+1);
    if (expires.getUTCMonth() !== now.getUTCMonth()) expires.setUTCDate(0);
    const id = data.requestId, db = env.LECTURE_DB;
    const inserted = await db.prepare(
      'INSERT INTO lecture_inquiries(id,created_at,expires_at,name,email,organization,attendees,schedule,duration,topic,consent) VALUES(?,?,?,?,?,?,?,?,?,?,1) ON CONFLICT(id) DO NOTHING'
    ).bind(id,now.toISOString(),expires.toISOString(),f.name,f.email,f.organization,f.attendees,f.schedule,f.duration,f.topic).run();
    if (!inserted.success) return reply(503);
    if (inserted.meta.changes === 1) {
      const notify = async () => {
        let status = 'failed';
        try { await deps.send(message(f,id,now)); status = 'sent'; } catch { /* The saved inquiry remains available. */ }
        await db.prepare('UPDATE lecture_inquiries SET mail_status=? WHERE id=?').bind(status,id).run();
      };
      const task = notify().catch(()=>{}); // A tracking failure leaves the row pending.
      if (deps.waitUntil) deps.waitUntil(task); else await task;
    }
    return reply(200);
  } catch { return reply(503); }
}
