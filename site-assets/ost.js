(()=>{
'use strict';
const $=s=>document.querySelector(s), view=$('#os-view'),player=$('#os-player'),audio=$('#os-audio'),dialog=$('#os-list'),notice=$('#os-notice');
const backdrops={'707':'/assets/hero/s3-ep6-gate-poster.5918587ba3f9.jpg',inspector:'/assets/hero/inspector-ep1-poster.463f8bb2cd2e.jpg'};
const covers={'707':'/ost-sleeves/fall707.webp',inspector:'/ost-sleeves/inspector.webp'};
const singles=new Set('t20304 t20303 t20302 t20301 t478 t477 t838 t837 t873 t872 t867 t868 t849 t848 t535 t842 t536 t537 t538 t433 t435 t431 t436 t132 t108 t137 t134 t122 t121 t118 t116 t114 t109 t72 t71 t51 t25 t26 t34 t35 t469 t5 t7 t9'.split(' '));
const artwork=t=>singles.has(t.id)?'/ost-sleeves/'+t.id+'.webp':covers[t.album];
const names={'707':'FALL 707',inspector:'낙하: 감찰관'};
const icons={
 play:'M7 4v16l13-8z',pause:'M6 4h4v16H6zM14 4h4v16h-4z',
 prev:'M5 4v16M19 5 8 12l11 7z',next:'M19 4v16M5 5l11 7-11 7z',
 repeat:'M4 11V8q0-3 3-3h13l-3-3m3 3-3 3M20 13v3q0 3-3 3H4l3 3m-3-3 3-3',
 shuffle:'M3 5h2c6 0 8 14 13 14h3l-3-3m3 3-3 3M3 19h2c2 0 4-2 5-4m4-6q2-4 5-4h2l-3-3m3 3-3 3',
 list:'M3 5h18M3 11h18M3 17h10M18 15l4 3-4 3z',close:'M5 5l14 14M19 5 5 19',
 search:'M17 10a7 7 0 1 1-14 0 7 7 0 1 1 14 0M15 15l6 6',back:'M20 12H4m7-7-7 7 7 7',
 add:'M12 5v14M5 12h14',muted:'M3 9h4l5-4v14l-5-4H3zM16 9l6 6m0-6-6 6',sound:'M3 9h4l5-4v14l-5-4H3zM16 8q4 4 0 8m3-11q7 7 0 14',
 stop:'M6 6h12v12H6z'};
const ico=k=>'<svg aria-hidden="true" viewBox="0 0 24 24"><path d="'+icons[k]+'" fill="'+(['play','pause','stop'].includes(k)?'currentColor':'none')+'" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>';
const esc=s=>String(s).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
const fmt=t=>Math.floor((t||0)/60)+':'+String(Math.floor((t||0)%60)).padStart(2,'0');
const button=(action,label,k,cls='')=>'<button type="button" class="os-btn '+cls+'" aria-label="'+esc(label)+'" title="'+esc(label)+'" data-os="'+action+'">'+ico(k)+'</button>';
const streaming=true;
const store='d9-ost-ko-v2';
let tracks=[],byId=new Map(),queue=[],current='',repeat=0,shuffle=false,historyIds=[],shown=[],loading=0,controller,objectURL,expiry=0,ready=false,pending=false;
// Some mobile browsers expose volume but ignore writes. Probe before loading a source.
const nativeLevel=(()=>{try{audio.volume=.5;const ok=audio.volume===.5;audio.volume=1;return ok}catch{return false}})();
const codec='audio/mp4; codecs="mp4a.40.2"';
const Stream=[window.MediaSource,window.ManagedMediaSource].find(M=>M?.isTypeSupported?.(codec));
const Context=window.AudioContext||window.webkitAudioContext;
let level=1,previousLevel=1,ctx,gain,volumeMode=nativeLevel?'native':Stream&&Context?'gain':'device';
function applyVolume(){
 audio.muted=level===0;
 if(volumeMode==='native')audio.volume=level;
 if(gain)gain.gain.setTargetAtTime(level,ctx.currentTime,.012);
}
function unlockVolume(){
 if(volumeMode!=='gain')return;
 try{
  if(!gain){
   ctx=new Context();
   const node=ctx.createGain();
   node.gain.value=level;node.connect(ctx.destination);
   ctx.createMediaElementSource(audio).connect(node);gain=node;
   if(Stream===window.ManagedMediaSource)audio.disableRemotePlayback=true;
  }
  if(ctx.state!=='running')ctx.resume().catch(()=>toast('재생을 다시 눌러 주세요.'));
 }catch{
  volumeMode='device';if(level>0)level=1;
  toast('이 기기에서는 옆면 음량 버튼으로 조절해 주세요.');
 }
}
function showVolume(){
 const b=$('.os-mute'),slider=$('.os-level input');
 if(!b)return;
 b.innerHTML=ico(level?'sound':'muted');
 b.title=level?'음소거':'음소거 해제';b.setAttribute('aria-label',b.title);
 if(slider){
  const pct=Math.round(level*100)+'%';
  slider.value=String(level);slider.setAttribute('aria-valuetext',pct);$('.os-level span').textContent=pct;
 }
}
function setVolume(v){
 if(!Number.isFinite(v))return;
 level=Math.max(0,Math.min(v,1));
 if(level)previousLevel=level;
 applyVolume();showVolume();save()
}
function save(){try{localStorage.setItem(store,JSON.stringify({queue,current,repeat,shuffle,volume:level,previousLevel}))}catch{}}
function releaseLabel(t){return names[t.album]}
function row(t,n,queued=false){
 if(!streaming)return '<div class="os-row" data-song="'+t.id+'"><span class="os-cover"><img alt="" loading="lazy" src="'+artwork(t)+'"></span><a href="#track/'+t.id+'"><strong>'+esc(t.title)+'</strong><small>'+esc(releaseLabel(t))+'</small></a><time>'+fmt(t.duration)+'</time><a class="os-read" href="#track/'+t.id+'" aria-label="'+esc(t.title)+' 가사 보기">'+(t.lyrics?'가사':'보기')+'</a></div>';
 return '<div class="os-row" data-song="'+t.id+'"><button type="button" class="os-cover" data-os="'+(queued?'select':'start')+':'+t.id+'" aria-label="'+esc(t.title)+' 재생"><img loading="lazy" decoding="async" alt="" src="'+artwork(t)+'">'+ico('play')+'</button>'+
 '<a href="#track/'+t.id+'"><strong>'+esc(t.title)+'</strong><small>'+esc(releaseLabel(t))+'</small></a><time>'+fmt(t.duration)+'</time>'+
 (queued?button('remove:'+t.id,'목록에서 삭제','close'):button('add:'+t.id,'재생 목록에 추가','add'))+'</div>'
}
function render(){
 const [type,id]=location.hash.slice(1).split('/'),t=byId.get(id),album=type==='album'&&Object.hasOwn(names,id),song=type==='track'&&t;
 if(dialog.open)dialog.close();
 const list=album?tracks.filter(x=>x.album===id):tracks;
 const feature=song?t:list[0],key=album?id:feature?.album||'inspector';
 const home=!album&&!song;
 const heading=song?esc(t.title):album?names[id]:'OST';
 let html='<section class="os-hero'+(home?'':song?' os-release os-single':' os-release')+'"><img class="os-backdrop" src="'+(song?artwork(t):backdrops[key])+'" alt="">'+
 (home?'':'<div class="os-sleeve"><img class="os-art" src="'+(song?artwork(t):covers[key])+'" alt="'+(song?esc(t.title):esc(names[key]))+' OST"></div>')+
 '<div class="os-head">'+(home?'':'<a href="#home">'+ico('back')+' OST</a>')+
 '<p class="os-label">'+(home?'DRA9ON CINEMA　 /　 ORIGINAL SOUNDTRACK':song?'TRACK　 /　 '+names[key]:'ORIGINAL SOUNDTRACK　 /　 '+list.length+'곡')+'</p><h1>'+heading+'</h1>';
 if(feature&&!streaming){
 html+='<div class="os-actions">'+(song?'':home?'<a class="os-jump" href="#track/'+feature.id+'">'+esc(feature.title)+'　가사 보기 ↗</a>':'<a class="os-jump" href="#track/'+feature.id+'">첫 곡 가사 보기 ↗</a>')+'<span class="os-wait">스트리밍 준비 중</span></div>';
 }else if(feature){
 html+='<div class="os-actions"><button class="os-main" data-os="'+(album?'all':'start:'+feature.id)+'">'+ico('play')+(song?'재생':album?'전체 재생':'최신곡 재생')+'</button>'+
 (home?'<a href="#track/'+feature.id+'">'+esc(feature.title)+'</a>':album?button('mix','앨범 셔플 재생','shuffle'):button('add:'+t.id,'목록에 추가','add'))+'</div>';
 }
 html+='</div></section><div class="os-body">';
 if(song){
 html+='<div class="os-bar"><label>'+ico('search')+'<input type="search" id="os-search" placeholder="곡 제목 검색" aria-label="곡 제목 검색"></label></div><div id="os-results"></div>';
 html+='<div class="os-detail"><section><h2>수록 앨범</h2><a class="os-related" href="#album/'+key+'">'+names[key]+'　↗</a>';
 html+='</section>'+(t.lyrics?'<section><h2>가사</h2><p class="os-lyrics">'+esc(t.lyrics)+'</p></section>':'')+'</div>';
 }else{
 if(home)html+='<section><h2>작품별 앨범</h2><div class="os-albums">'+['707','inspector'].map(k=>'<article class="os-album"><a href="#album/'+k+'"><img alt="" src="'+covers[k]+'"><div><small>ORIGINAL SOUNDTRACK</small><strong>'+names[k]+'</strong></div><span>'+tracks.filter(x=>x.album===k).length+'곡</span></a>'+(streaming?'<button type="button" class="os-album-start" data-os="all:'+k+'" aria-label="'+names[k]+' 전체 재생">'+ico('play')+'전체 재생</button>':'')+'</article>').join('')+'</div></section>';
 html+='<section><div class="os-bar"><h2>'+(home?'새로 올린 곡':'수록곡')+'</h2><label>'+ico('search')+'<input type="search" id="os-search" placeholder="곡 제목 검색" aria-label="곡 제목 검색"></label></div><div id="os-results"></div></section>';
 }
 view.innerHTML=html+'</div>';
 const search=$('#os-search');
 function filter(){
  const term=search.value.trim().normalize().toLocaleLowerCase();
  if(song&&!term){shown=[t];$('#os-results').replaceChildren();return}
  shown=list.filter(v=>v.title.normalize().toLocaleLowerCase().includes(term));
  $('#os-results').innerHTML=shown.map((v,i)=>row(v,i)).join('')||'<p>'+(term?'일치하는 곡이 없습니다.':'아직 등록된 곡이 없습니다.')+'</p>';highlight()
 }
 if(search){filter();search.oninput=filter}else shown=[t];
 document.title=heading+' | DRA9ON CINEMA';
}
function highlight(){
 for(const el of document.querySelectorAll('.os-row')){
  const active=el.dataset.song===current;
  el.classList.toggle('os-current',active);
  const btn=el.querySelector('button.os-cover');
  if(!btn)continue;
  const icon=active&&(!audio.paused||pending)?'pause':'play';
  if(btn.dataset.icon!==icon){
   btn.dataset.icon=icon;
   btn.querySelector('svg').outerHTML=ico(icon);
   btn.setAttribute('aria-label',byId.get(el.dataset.song).title+(icon==='play'?' 재생':' 일시정지'));
  }
 }
}
function controls(){
 const t=byId.get(current);player.hidden=!t;if(!t)return;
 player.innerHTML='<a class="os-now" href="#track/'+current+'"><img alt="" src="'+artwork(t)+'"><span><strong>'+esc(t.title)+'</strong><small>'+esc(releaseLabel(t))+'</small></span></a><div class="os-buttons">'+
 button('shuffle','셔플','shuffle')+button('prev','이전 곡','prev')+button('toggle','재생','play','os-toggle')+button('next','다음 곡','next')+button('repeat','반복','repeat')+'</div>'+
 '<div class="os-line"><time>0:00</time><input aria-label="재생 위치" type="range" step=".1" min="0" max="'+t.duration+'" value="0"><time>'+fmt(t.duration)+'</time></div><div class="os-extra">'+button('stop','정지','stop')+
 button('mute','음소거','sound','os-mute')+(volumeMode==='device'?'<small class="os-device">기기 음량</small>':'<label class="os-level"><input type="range" aria-label="음량" min="0" max="1" step=".01" value="'+level+'"><span></span></label>')+button('list','재생 목록','list')+'</div>';
 $('.os-line input').oninput=e=>seek(Number(e.target.value));
 const volumeInput=$('.os-level input');
 if(volumeInput)volumeInput.oninput=e=>setVolume(Number(e.target.value));
 showVolume();
 paint();highlight()
}
function paint(){
 if(player.hidden)return;
 highlight();
 const b=$('.os-toggle'),playing=!audio.paused||pending;
 b.innerHTML=ico(playing?'pause':'play');b.setAttribute('aria-label',b.title=playing?'일시정지':'재생');
 for(const k of ['shuffle','repeat']){
 const btn=player.querySelector('[data-os="'+k+'"]');btn.setAttribute('aria-pressed',String(k==='repeat'?!!repeat:shuffle));
 if(k==='repeat'){btn.dataset.one=repeat===2?'1':'';btn.setAttribute('aria-label',btn.title=['반복 꺼짐','전체 반복','한 곡 반복'][repeat])}
 }
 if('mediaSession' in navigator)navigator.mediaSession.playbackState=audio.paused?'paused':'playing';
}
function queueView(){
 dialog.innerHTML='<div class="os-bar"><h2>재생 목록</h2>'+button('close','닫기','close')+'</div>'+queue.map((id,i)=>row(byId.get(id),i,true)).join('');
 highlight();if(!dialog.open)dialog.showModal()
}
function toast(s){notice.textContent=s;clearTimeout(toast.timer);toast.timer=setTimeout(()=>notice.textContent='',3800)}
function reset(){
 ++loading;pending=false;ready=false;controller?.abort();audio.pause();audio.removeAttribute('src');audio.load();
 if(objectURL)URL.revokeObjectURL(objectURL);objectURL=null;expiry=0;paint()
}
async function read(url,signal,kind){
 const res=await fetch(url,{method:kind==='json'?'POST':'GET',headers:kind==='json'?{'X-OST-Player':'1'}:{},signal,cache:'no-store',credentials:'same-origin'});
 if(!res.ok)throw Error('stream '+res.status);return res[kind]()
}
function waitFor(el,type,signal){
 return new Promise((ok,no)=>{
  function end(e){el.removeEventListener(type,end);el.removeEventListener('error',end);signal.removeEventListener('abort',end);e.type===type?ok():no(Error(e.type))}
  if(signal.aborted)return no(Error('aborted'));
  el.addEventListener(type,end);el.addEventListener('error',end);signal.addEventListener('abort',end)
 })
}
async function sessionURL(id,signal){
 const issued=Math.floor(Date.now()/1000);
 const session=await read('/ost-stream/'+id+'/session',signal,'json');
 if(signal.aborted)throw Error('aborted');
 expiry=session.ttl?issued+session.ttl:session.exp;
 return session.manifest
}
async function playlist(url,signal){
 const text=await read(url,signal,'text');
 const files=text.split(/\r?\n/).map(l=>l.match(/^#EXT-X-MAP:URI="([^"]+)"/)?.[1]||l).filter(l=>l.startsWith('/ost-stream/'));
 if(files.length<2)throw Error('manifest');
 return files
}
async function source(url,signal,start){
 if(volumeMode!=='gain'&&audio.canPlayType('application/vnd.apple.mpegurl')){
  audio.src=url;audio.currentTime=start;await audio.play();return
 }
 const mime=codec;
 if(!Stream)throw Error('unsupported');
 const mse=new Stream();objectURL=URL.createObjectURL(mse);
 const opened=waitFor(mse,'sourceopen',signal);
 audio.src=objectURL;
 if(volumeMode==='gain')audio.play().catch(()=>{});
 await opened;
 let files=await playlist(url,signal);
 const sb=mse.addSourceBuffer(mime);
 for(let i=0;i<files.length;i++){
  // Limit speculative reads when a listener pauses or skips a song.
  while(!signal.aborted&&sb.buffered.length&&sb.buffered.end(sb.buffered.length-1)>audio.currentTime+24){
   await waitFor(audio,'timeupdate',signal);
  }
  if(signal.aborted)return;
  if(expiry<=Date.now()/1000+15){
   const renewed=await playlist(await sessionURL(current,signal),signal);
   if(renewed.length!==files.length)throw Error('playlist changed');
   files=renewed;
  }
  const bytes=await read(files[i],signal,'arrayBuffer');
  if(signal.aborted)return;
  const done=waitFor(sb,'updateend',signal);sb.appendBuffer(bytes);await done;
  if(i===1){mse.duration=byId.get(current).duration+1;audio.currentTime=start;audio.play().catch(()=>{if(!signal.aborted)toast('재생 버튼을 다시 눌러 주세요.')});pending=false;paint()}
 }
 if(!signal.aborted&&mse.readyState==='open')mse.endOfStream()
}
async function play(id,start=0){
 if(!streaming)return;
 if(!byId.has(id))return;
 unlockVolume();applyVolume();
 reset();const token=loading;controller=new AbortController();const signal=controller.signal;
 if(current&&current!==id)historyIds.push(current);
 current=id;save();pending=true;controls();
 const t=byId.get(id);
 if('mediaSession'in navigator&&window.MediaMetadata)navigator.mediaSession.metadata=new MediaMetadata({title:t.title,artist:'DRA9ON CINEMA',album:names[t.album],artwork:[{src:new URL(artwork(t),location.origin).href,type:'image/webp',sizes:'900x900'}]});
 try{
  const url=await sessionURL(id,signal);
  if(token!==loading)return;
  ready=true;await source(url,signal,start)
 }catch(e){if(token===loading){ready=false;toast(e.message==='stream 429'?'재생 요청이 많습니다. 1분 뒤에 다시 시도해 주세요.':'재생할 수 없습니다. 잠시 후 다시 시도해 주세요.')}}
 finally{if(token===loading){pending=false;paint()}}
}
function resume(){
 unlockVolume();applyVolume();
 const remaining=(byId.get(current)?.duration||0)-(audio.currentTime||0);
 if(!ready||expiry<=Date.now()/1000+(objectURL?5:remaining+20))return play(current,audio.currentTime||0);
 audio.play().catch(()=>toast('재생 버튼을 다시 눌러 주세요.'))
}
function seek(n){if(ready)audio.currentTime=Math.min(byId.get(current).duration,Math.max(0,n))}
function move(d,ended=false){
 if(!queue.length)return;
 if(queue.length===1&&!ended&&tracks.length>1)queue=tracks.map(t=>t.id);
 if(ended&&repeat===2)return play(current);
 let i=queue.indexOf(current)+d;
 if(shuffle&&queue.length>1){
 if(d<0&&historyIds.length){const last=historyIds.pop();if(queue.includes(last)){play(last);historyIds.pop();return}}
 const unseen=queue.filter(k=>k!==current&&!historyIds.includes(k));
 if(!unseen.length&&ended&&!repeat){paint();return}
 if(!unseen.length)historyIds=[];
 const choices=unseen.length?unseen:queue.filter(k=>k!==current);
 return play(choices[Math.floor(Math.random()*choices.length)])
 }
 if(ended&&i===queue.length&&!repeat){paint();return}
 play(queue[(i+queue.length)%queue.length])
}
function pause(){if(pending&&audio.paused)reset();else audio.pause()}
document.addEventListener('click',e=>{
 const link=e.target.closest('a[href]');
 if(link&&(!audio.paused||pending)&&!link.getAttribute('href').startsWith('#')&&link.origin===location.origin&&!link.target){
 link.target='_blank';link.rel='noopener';setTimeout(()=>link.removeAttribute('target'),0)
 }
 const el=e.target.closest('[data-os]');if(!el)return;
 const [cmd,id]=el.dataset.os.split(':');
 if(['all','mix','start'].includes(cmd)){
 if(cmd==='start'&&id===current&&(ready||pending))return audio.paused&&!pending?resume():pause();
 const album=cmd==='all'&&id?id:location.hash.split('/')[1];
 const items=cmd==='start'?(shown.some(t=>t.id===id)?shown:[byId.get(id)]):tracks.filter(t=>t.album===album);
 if(!items.length)return;
 queue=items.map(x=>x.id);historyIds=[];shuffle=cmd==='mix';if(repeat===2)repeat=0;
 play(cmd==='start'?id:queue[shuffle?Math.floor(Math.random()*queue.length):0]);historyIds=[];return
 }
 if(cmd==='add'){
 if(queue.includes(id))return toast('이미 재생 목록에 있습니다.');
 queue.push(id);if(!current)current=id;save();controls();toast('재생 목록에 추가했습니다.');return
 }
 if(cmd==='remove'){
 queue=queue.filter(k=>k!==id);
 if(current===id){reset();current=queue[0]||'';controls()}
 save();if(queue.length)queueView();else dialog.close();return
 }
 if(cmd==='select'){dialog.close();if(id===current)return audio.paused&&!pending?resume():pause();play(id);return}
 if(cmd==='list')queueView();
 if(cmd==='close')dialog.close();
 if(cmd==='stop')reset();
 if(cmd==='mute'){setVolume(level?0:previousLevel);if(volumeMode==='device')toast('세부 음량은 기기 옆면 버튼으로 조절해 주세요.');return}
 if(cmd==='toggle')audio.paused&&!pending?resume():pause();
 if(cmd==='next'||cmd==='prev')move(cmd==='next'?1:-1);
 if(cmd==='shuffle'){shuffle=!shuffle;historyIds=[];toast(shuffle?'셔플 켜짐':'셔플 꺼짐')}
 if(cmd==='repeat'){repeat=(repeat+1)%3;toast(['반복 꺼짐','전체 반복','한 곡 반복'][repeat])}
 paint();save()
});
audio.ontimeupdate=()=>{
 if(player.hidden)return;
 $('.os-line input').value=audio.currentTime||0;
 $('.os-line time').textContent=fmt(audio.currentTime);
 if(navigator.mediaSession?.setPositionState&&Number.isFinite(audio.duration)&&audio.duration>0)navigator.mediaSession.setPositionState({duration:audio.duration,position:Math.min(audio.duration,audio.currentTime),playbackRate:1})
};
audio.onplay=()=>{pending=false;paint()};audio.onpause=paint;audio.onended=()=>move(1,true);
audio.onerror=()=>{if(audio.hasAttribute('src')&&!controller?.signal.aborted){ready=false;toast('스트림을 다시 연결하려면 재생을 눌러 주세요.')}};
if(streaming&&'mediaSession'in navigator)for(const [k,fn] of Object.entries({play:resume,pause,stop:reset,previoustrack:()=>move(-1),nexttrack:()=>move(1),seekto:e=>seek(e.seekTime),seekforward:e=>seek(audio.currentTime+(e.seekOffset||10)),seekbackward:e=>seek(audio.currentTime-(e.seekOffset||10))})){try{navigator.mediaSession.setActionHandler(k,fn)}catch{}}
fetch('/ost/catalog.json',{cache:'no-store'}).then(r=>r.json()).then(data=>{
 tracks=data.filter(t=>/^[a-z0-9-]{1,64}$/.test(t.id)&&Object.hasOwn(names,t.album)).sort((a,b)=>b.added-a.added);
 byId=new Map(tracks.map(t=>[t.id,t]));
 if(streaming)try{
 const s=JSON.parse(localStorage.getItem(store)||'{}');
 queue=Array.isArray(s.queue)?s.queue.filter(k=>byId.has(k)):[];
 current=queue.includes(s.current)?s.current:queue[0]||'';
 shuffle=!!s.shuffle;repeat=[0,1,2].includes(s.repeat)?s.repeat:0;
 if(s.previousLevel>0&&s.previousLevel<=1&&typeof s.previousLevel==='number')previousLevel=s.previousLevel;
 if(typeof s.volume==='number'&&s.volume>=0&&s.volume<=1){
  level=volumeMode==='device'&&s.volume>0?1:s.volume;
  if(level)previousLevel=level;
 }
 applyVolume()
 }catch{}
 if(streaming&&!current&&tracks.length){current=tracks[0].id;queue=[current]}
 render();controls();
 const active=document.querySelector('.home-explore-primary [aria-current="page"]');
 if(active&&active.parentElement.scrollWidth>active.parentElement.clientWidth)active.parentElement.scrollLeft=active.offsetLeft-active.parentElement.offsetLeft-12;
 window.addEventListener('hashchange',()=>{render();window.scrollTo(0,0);view.focus({preventScroll:true})})
}).catch(()=>{view.textContent='목록을 불러오지 못했습니다. 새로고침해 주세요.'});
})();
