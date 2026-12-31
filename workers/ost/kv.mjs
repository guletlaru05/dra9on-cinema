import player from './index.mjs';
import packs from './packs.mjs';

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
  try{
   if(url.pathname===base||url.pathname.startsWith(base+"/"))return await transfer(req,env,url);
   return await player.fetch(req,{ORIGIN:env.ORIGIN,SIGNING_KEY:env.SIGNING_KEY,limits:env,AUDIO:binding(env.HLS)});
  }catch(err){
   if(err instanceof RangeError && /^\d+$/.test(err.message))return new Response(null,{status:416,headers:{'Content-Range':'bytes */'+err.message,'Cache-Control':'no-store'}});
   return new Response(null,{status:503,headers:{'Cache-Control':'no-store'}});
  }
 }
};

// One release only. Hashes bind a random envelope and the approved payload.
const batch=[["44fa6d6cee2a356e824ecfdc4a9f12a525f7121ff707dcb0f33b9a31d39cc483",489501,"10f49f38c723537e9ce33fa2b6d5e05f1614d0ba79ff2c26d9c45a2d92abc4a1"],["ee4760cf2f6e1d8bb72674930da0662d9434fe96d53288de02e4be4bbf7bb1f9",743866,"1f50fd6568b5f494c11ba9b07bfef0055b12fcf7a373fba14e10a185144c17ee"],["5f4771cd7849497939e09f6d70d352a36f67d89f7ef6d0948a08fc87546658ee",740292,"beaa6d99be61d65b3eae2c7de0caadded0cdb773cfc6d61a334710d4d7bf5633"],["e9b2846dbd0ef9556c819ab41a5175fd62c2cb093acea1ba37da1bb329dda475",747094,"a01d3d3b1d1a3fb90dcf700d0d9f4b113cb1dfb6d6b7009eea9d4c5549d757e4"],["e71b704ff71b0f455875b5be14a1df31e5ef4c1e0c80bb5d58c12f2a1f99b94e",749072,"758b75e24f74120fcc97d0190a0a50b69111f8e8435d5d55334236ab933915d5"],["6511f181c7a0a74ab07c7e0fb3f5aa7a8b0580fb4bd99320396b8d20bf1cdfde",742228,"5a7e61fac9606d1e7696fad4ee1eb06eb02121c9e97cfd29db57ece3683a6df1"],["cd62c6d24148b4a2c9ca987908b11a6abaa50a982337f12d15ad87360bf71ec2",367872,"ca4114226617746f37c9745fe1663fff880b4f6a31f04bdca81f8303619add47"],["19f54b92f262cdb05e084b090c7b1aff5f6cee451197656bc2d43ff649a6a852",492176,"137fd40a2f724c5c05c3be2c33056c81cc291f2f83248259dff6df52628ea5d7"],["421c26f4ac20204dde0a069fa9147d0524c47b5bb11c94ec6a6da554079aa140",743520,"5060827eb90b88f09c783cf05fb7e2824744aa60855df8c6f4d5fb971669da8d"],["b2c71096970054eef83c0fde5e66de3c7bc866e15e752c886ec2798a66db3ead",739064,"b7740c26f5946b30a3d49b8e6cf507f6629906d3eb025df391ccbf03a1a84460"],["0f20d14a9ce7b9bd03b447fa66623ab7e382dc3f276b1ec15f28902126aafe55",737668,"808235c02a90293d7aa8a9429d496c11b663dbdccd8ed32ef5073706c7c89a7b"],["b71bcff50024da0d521dfa0c2a8c2f425ce7766f70fd1dfe179a33869c6adac5",741261,"ec809f6eecbc9ad4335f20845504b0715d0e5a03fbffd0a64004de43c44c6acb"],["d7e2f8707bea35a6f3861bed258dc83cda9f070c3d44c9011db628e1379887da",737702,"c12d978eb6a8d9c41676bbca5ffa6c8267d9b5e0830e32f28f18ba93fdfa3e2f"],["f87745b5ffafa066f574aefd05ba7fdc5c47efdd17abe52a37dffd84397874bc",148720,"e8dc76f833b6eb8ef7b25263119b2375c81cd36c4e37a61f0aea91b6636e77e0"],["a6bfe7d9e560dcb6053c704cc03c08f4f90d142980aa996451367646f7840a15",490831,"98746f3e932b0b9833e42314ebedadd2cd60bf80244e30332d5ef865fdeca6ce"],["2ba52ff56e66aedf37aadbdd4649d0da637fec278b12d75235ef6edd428355e8",742741,"a208c5932159d86e0344e692717e2f77093e26e8a4b7799dd621311931d1577d"],["354db814beb39c5df543e0d6ce65557f0c4ca90fcd1549a2f1076a984d0add60",741632,"d5fd5c3f168099efb0b5f945608e406b3f203da5b7c50907f41fcf82694961af"],["3454b68f557d58b06af3045df04a5d52891f73c1de66178b95cedebd3ab7577e",742795,"e512419c6ab3bff40d90a381b88fce823137d96d68e8506a1f0aa63d657b5f20"],["0ac4bd3d2c9deb7cc8ca9a87147a5454c9504c147a1fec6eb8075a66b0d9c951",745473,"bd92fe3d6b76dd0c300e7559dc29d0d72cb8acadf5d81e45d03b2ae43931812d"],["8c80d3e3716915a05ba5377dfdd302fd2c1ccbdc36c17fbde6f8eb60668f429d",741970,"f94da12748b660254d34766e0e533870463f24cad58c1104631db63f31e52dd0"],["a8509b7129493ad37ea8dd10602e1203b5073115f5dca38e3ec442d375a8f68f",741251,"3320ab573d9e9ab3d1ab024176b403ec0c9c39476f3bb91929ba45a3e9b587e1"],["4f7cdb5c1e9dd85fcd41d8339a26c65ed536782e3732294c9e49d207e4dfe8f4",743393,"bb9a00eaa8660138fa8e27d09223c11a824ea2a2f14e1cf5f4e239141abed4a6"],["561537bd1405ed0afcb22a7828db1aacc3cccb71d69b6eff2b9782d36962f101",277578,"539c2e51c8543e35cf403de496ab8e87844ea294feceb2120e1a362f3127537b"],["9753871262e9247f72ddc6f94767801a2366a0b414c6dc130c090375ed6ffab6",493390,"5108e64d0401ee527d0f083788ecac4e783d665c9b95a8ff2761cd51893b6229"],["e6377b2d55f0a8cfbdd9bd0fabecbc3776aafb7231742368f03a089493b28496",740676,"771723961854a36863aeb00f996b8c7b0891d6068d955c0aa4d9f1567c802d6a"],["27cb4fba75df2fea26c7abbc8d65e0c40d2a16eee8aa13b8154c7c0f4e1e210e",741414,"73e77798f4a120de6673631a4db883bf7a6df57aae31345b4fbb63dad43caa3b"],["833b4eeacb5ae4bbf98e664467791f8651728b88a44f3095613e4f4ec34dae44",744205,"c2d8ace10fa12e7c8d84b84b22bca2c505906a120a5d82b022cd41b09763fd7d"],["8dbe3417ecb2482d55c41e48be128a3679695814639e688ed731980e1b762207",746417,"d287abae4c5c7e5e5c9b9165038db64ad7d0d5e850aceb33b5de2eb24430d496"],["4735b45a51e56ea84a0a3e4bb7d553ca1e7349a8f804fa0106bc10429888a823",748994,"b79517b1fc3e8bcb7d9043a18ae00dbca51dd523dee4a7bffbbd920eb70dd24d"],["6703937499afc661a41070e8c91e5d90de45b24ec5419ac398a43a31a20ba6a1",746276,"5764062503dae31f27b36f25aa57bf3293382cdaba5e443e05bd5de9f9d94936"],["1f47c2d7bccf2df6aca23d64db77b42cedf4fcf63af8d7a46597ea824b41867f",742049,"1c6dc751592dc58c58e400dee8226f8be8527df19e9cf709cbb6f9d69c78a72b"],["6ad871caa8b1f1e29d2f6137f66629b2a9431206e1e99798f363ad081fb3276e",744976,"c8bbaaf8ff316deb81d0b83c7f16f34171cf179f5a153b40565f9492040e5219"],["fb0a007576f13ad163ab4395f88bd94acd82a0143cef7fbc4dd4334e823bc14c",748765,"5566bfdbd5430b7b6d747287cdc11fa1e7d6af85b5a80e3e33d17ffc5f5f6449"],["b620f601a55b8fd53da5bb46fe4ea2203d31004d0060c81912f2f9149f5a694c",744826,"30623d3df7f236ed501eb9598172f0186e3fe6f8fe1dcdee6716727922669426"],["bc76ffa15400b51bd64d73bb3c595d1f5f6daede907284db00a25a8b2671ff35",159474,"eadfd1fe2c0cc4196ce2405e2e11596131af3f628c12e0f5593c0e2cb675e603"]];
const base='/ost-stream/batch-s203';
const until=1798762618179;
const reply=(status,body='',type='text/plain')=>new Response(body,{status,headers:{'Content-Type':type+'; charset=utf-8','Cache-Control':'no-store','X-Content-Type-Options':'nosniff','X-Robots-Tag':'noindex, nofollow',"Content-Security-Policy":"default-src 'none'; script-src 'self'; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'"}});
const page='<!doctype html><html lang="ko"><meta charset="utf-8"><title>DRA9ON OST · S2 03</title><h1>감찰관 OST 4곡 전송</h1><input type="file" accept=".bin"><button disabled>비공개 KV에 저장 및 검증</button><p role="status">승인된 35묶음 전용</p><script src="'+base+'/run.js"></script></html>';
const clientSource="async function client(batch,base){\n const input=document.querySelector('input'),btn=document.querySelector('button'),out=document.querySelector('p');\n input.onchange=()=>{btn.disabled=!input.files.length;out.textContent=input.files[0]?.name+' · '+input.files[0]?.size+' bytes'};\n btn.onclick=async()=>{\n  btn.disabled=input.disabled=true;\n  try{\n   const f=input.files[0],buf=await f.arrayBuffer(),queue=[];let pos=0,done=0;\n   for(const [index,[hash,n]] of batch.entries()){\n    const data=buf.slice(pos,pos+n);pos+=n;\n    const hex=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',data)),x=>x.toString(16).padStart(2,'0')).join('');\n    if(hex!==hash)throw Error('확인 실패 '+index);\n    queue.push({data,index});\n   }\n   if(pos!==buf.byteLength)throw Error('크기 불일치');\n   for(const action of ['save','check']){\n    done=0;const jobs=queue.slice();\n    const run=async()=>{\n     while(jobs.length){\n      const {index,data}=jobs.shift();\n      const r=await fetch(base+'/'+action+'/'+index,{method:'POST',headers:{'Content-Type':'application/octet-stream'},body:data,redirect:'error'});\n      if(r.status!==200||await r.text()!=='OK'){jobs.length=0;throw Error(action+' '+index+' HTTP '+r.status)}\n      out.textContent=(action==='save'?'저장 ':'재검증 ')+(++done)+' / '+batch.length;\n     }\n    };\n    const results=await Promise.allSettled([run(),run(),run()]);for(const r of results)if(r.status==='rejected')throw r.reason;\n   }\n   out.textContent='35 / 35 저장 및 원격 해시 검증 완료';\n  }catch(e){out.textContent='오류 '+e.message;input.disabled=btn.disabled=false}\n }\n}\n";
const sha=async b=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',b)),x=>x.toString(16).padStart(2,'0')).join('');
async function transfer(req,env,url){
 if(Date.now()>until)return reply(404);
 const p=url.pathname;
 if(req.method==='GET'&&p===base)return reply(200,page,'text/html');
 if(req.method==='GET'&&p===base+'/run.js')return reply(200,'('+clientSource+')('+JSON.stringify(batch.map(([h,n])=>[h,n]))+',"'+base+'")','text/javascript');
 const m=/^\/(save|check)\/(\d{1,2})$/.exec(p.slice(base.length)),h=req.headers;
 if(!m||!batch[+m[2]]||req.method!=='POST'||h.get('Origin')!==env.ORIGIN||h.get('Sec-Fetch-Site')!=='same-origin'||h.get('Content-Type')!=='application/octet-stream')return reply(403);
 const [hash,length,digest]=batch[+m[2]];
 if(Number(h.get('content-length'))!==length)return reply(400);
 const b=await req.arrayBuffer();
 if(b.byteLength!==length||await sha(b)!==hash)return reply(403);
 const key='audio:'+digest;
 if(m[1]==='save'){
  const data=b.slice(32);
  if(await sha(data)!==digest)return reply(403);
  const found=await env.HLS.list({prefix:key,limit:1});
  if(!found.keys.some(k=>k.name===key))await env.HLS.put(key,data);
 }else{
  const data=await env.HLS.get(key,'arrayBuffer');
  if(!data||await sha(data)!==digest)return reply(409);
 }
 return reply(200,'OK');
}

