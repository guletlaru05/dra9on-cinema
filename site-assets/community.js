import {initializeApp} from 'https://www.gstatic.com/firebasejs/12.3.0/firebase-app.js';
import {getAuth,signInAnonymously,GoogleAuthProvider,signInWithPopup,signInWithRedirect,getRedirectResult,signOut,onAuthStateChanged,browserLocalPersistence,setPersistence} from 'https://www.gstatic.com/firebasejs/12.3.0/firebase-auth.js';
import {initializeFirestore,memoryLocalCache,doc,collection,getDoc,getDocs,getDocsFromServer,where,query,orderBy,limit,startAfter,writeBatch,serverTimestamp,updateDoc} from 'https://www.gstatic.com/firebasejs/12.3.0/firebase-firestore.js';
import {initializeAppCheck,ReCaptchaEnterpriseProvider,getToken} from 'https://www.gstatic.com/firebasejs/12.3.0/firebase-app-check.js';
import {createBoardAlerts} from './board-alerts.js';
const $=id=>document.getElementById(id),lang=document.documentElement.lang,en=lang==='en',t=(ko,eng)=>lang==='ko'?ko:window.D9Locale?.translate(ko,eng)||eng;
const readOnlyPreview=document.body.dataset.loungePreview==='true';
const config=window.D9_ENGAGEMENT_CONFIG,app=initializeApp(config,'d9-community'),auth=getAuth(app);
const db=initializeFirestore(app,{localCache:memoryLocalCache(),experimentalForceLongPolling:true});
const protection=initializeAppCheck(app,{provider:new ReCaptchaEnterpriseProvider(config.appCheckSiteKey),isTokenAutoRefreshEnabled:true});
const owner=user=>user?.email==='guletlaru05@gmail.com'&&user.emailVerified&&user.providerData.some(p=>p.providerId==='google.com');
const alerts=createBoardAlerts({auth,owner,t,appCheckToken:()=>deadline(getToken(protection,false)),baseline:async send=>{let cursor;for(let page=0;page<100;page++){await secured();const parts=[orderBy('createdAt','desc'),limit(10)];if(cursor)parts.push(startAfter(cursor));const result=await deadline(getDocs(query(collection(db,'communityPosts'),...parts)));await send(result.docs.map(d=>d.id),result.size<10);if(result.size<10)return;cursor=result.docs.at(-1);}throw Error('baseline incomplete');}});
let posts=[],lastPost,lastArchive,loading=false,writing=false,generation=0;
function text(id,value){$(id).textContent=value;}
function element(tag,content='',className=''){const el=document.createElement(tag);el.textContent=content;if(className)el.className=className;return el;}
function deadline(p,ms=20000){let timer;return Promise.race([p,new Promise((_,reject)=>timer=setTimeout(()=>reject(Error(t('연결 시간이 초과됐습니다. 다시 시도하세요.','Connection timed out. Please retry.'))),ms))]).finally(()=>clearTimeout(timer));}
async function secured(){await deadline(getToken(protection,false));}
function failure(error){return error.code==='permission-denied'?t('서버가 허용하지 않은 요청입니다. 보안 확인 또는 글쓰기 간격을 확인하고 다시 시도하세요.','The server denied this request. Check security verification or the posting interval and retry.'):t('처리하지 못했습니다. ','Could not complete this request. ')+(error.code||error.message||'');}
function date(value){return value?.toDate?value.toDate().toLocaleString(({ko:'ko-KR',en:'en-US',ja:'ja-JP',es:'es-ES'})[lang]||'en-US',{dateStyle:'medium',timeStyle:'short'}):'';}
function topic(value){return ({fan:tabName('fan'),notice:t('공지','Notice'),story:t('이야기','Story'),making:t('제작','Filmmaking'),character:t('캐릭터','Character'),other:t('기타','Other')})[value]||'';}
function postRow(snapshot){
 const data=snapshot.data(),row=element('tr','','board-row'),title=element('td','','board-title-cell'),link=element('a',data.title,'board-title-link');
 link.href='#post-'+snapshot.id;title.append(link);row.append(title);
 const values=[topic(data.topic),data.official?'DRA9ON CINEMA':data.nickname,date(data.createdAt),data.topic==='fan'&&!data.answer?'—':data.answer?t('답변 완료','Answered'):t('답변 대기','Awaiting reply')];
 const names=['topic','author','date','state'];
 values.forEach((value,index)=>row.append(element('td',value,'board-'+names[index]+'-cell')));
 if(data.answer)row.classList.add('has-answer');
 const thumbByTopic={character:'.fl-cast img',making:'.fl-slide:nth-child(2) img',story:'.fl-slide:nth-child(3) img',notice:'.fl-add img'};
 const image=$('main')?.querySelector?.(thumbByTopic[data.topic]||'.fl-slide img');
 if(image){
  const thumb=element('img','','fl-thumb');
  thumb.src=image.src;thumb.alt='';thumb.loading='lazy';
  title.append(thumb);
 }
 return row;
}
function postCard(snapshot){
 const data=snapshot.data(),card=element('article','','board-post');
 card.id='post-'+snapshot.id;if(data.answer)card.classList.add('has-answer');
 const heading=element('h3',data.title),meta=element('p',[topic(data.topic),data.official?'DRA9ON CINEMA · '+t('제작자','Creator'):t('방문자','Visitor')+' · '+data.nickname,date(data.createdAt),data.topic==='fan'&&!data.answer?'—':data.answer?t('답변 완료','Answered'):t('답변 대기','Awaiting reply')].join(' · '),'board-meta');heading.tabIndex=-1;card.append(heading,meta);
 if(data.answer)card.prepend(element('span',t('운영자 답변','Creator replied'),'board-replied-badge'));
 card.append(element('p',data.body,'qna-body'));
 if(data.answer){card.append(element('p','DRA9ON CINEMA · '+t('제작자 답변','Creator reply'),'section-eyebrow'),element('p',data.answer,'qna-body'),element('p',date(data.answeredAt),'board-meta'));}
 if(owner(auth.currentUser)&&!readOnlyPreview){
  const field=element('textarea');field.value=data.answer;field.rows=5;field.maxLength=5000;field.setAttribute('aria-label',t('공개 답변 작성','Write a public reply'));card.append(field);
  const actions=element('div','','tutorial-actions'),save=element('button',t('답변 게시','Publish reply'),'button button-white'),hide=element('button',t('글 숨기기','Hide post'),'button button-glass'),status=element('p','','tutorial-notice');save.type=hide.type='button';status.setAttribute('role','status');actions.append(save,hide);card.append(actions,status);
  save.addEventListener('click',async()=>{const answer=field.value.trim();if(answer.length<2){status.textContent=t('답변을 2자 이상 적어주세요.','Write at least 2 characters.');return;}save.disabled=hide.disabled=true;try{await secured();await deadline(updateDoc(snapshot.ref,{answer,answeredAt:serverTimestamp(),updatedAt:serverTimestamp()}));await alerts.changed(snapshot.id);status.textContent=t('답변을 공개 게시했습니다.','Reply published.');await loadPosts();}catch(error){status.textContent=failure(error);}finally{save.disabled=hide.disabled=false;}});
  hide.addEventListener('click',async()=>{if(!window.confirm(t('글을 공개 게시판에서 숨길까요? 보관함에서 복원할 수 있습니다.','Hide this post from the public board? You can restore it from the archive.')))return;save.disabled=hide.disabled=true;try{await secured();const current=await deadline(getDoc(snapshot.ref));if(!current.exists())return;const batch=writeBatch(db);batch.set(doc(db,'communityArchive',snapshot.id),{post:current.data(),archivedAt:serverTimestamp(),state:'hidden'});batch.delete(snapshot.ref);await deadline(batch.commit());await alerts.removed(snapshot.id);resetReports();location.hash=$('main').dataset.feed;await loadPosts();text('board-owner-status',t('글을 숨겼습니다. 보관함에서 복원할 수 있습니다.','Post hidden. It can be restored from the archive.'));}catch(error){status.textContent=failure(error);}finally{save.disabled=hide.disabled=false;}});
 }
 if(data.topic==='fan')addReport(card,snapshot);
 return card;
}
function renderPosts(){
 const filter=$('board-filter').value,feed=$('main')?.dataset?.feed||'questions';
 const visible=posts.filter(p=>{
  const d=p.data();
  if(d.topic==='notice'&&!d.official)return false;
  if(feed==='latest')return true;
  if(feed==='fans')return d.topic==='fan';
  if(feed==='news')return d.topic==='notice';
  return !['fan','notice'].includes(d.topic)&&(filter==='all'||d.topic===filter);
 }),focused=location.hash.match(/^#post-([A-Za-z0-9_-]{1,128})$/)?.[1];
 $('board-posts').replaceChildren(...visible.map(postRow));
 const selected=focused&&posts.find(p=>p.id===focused);
 $('board-detail-content').replaceChildren(...(selected?[postCard(selected)]:[]));
 if(focused){text('board-status',selected?'':loading?t('게시판을 불러오는 중…','Loading the board…'):t('글을 찾을 수 없습니다. 숨겨졌거나 삭제된 글일 수 있습니다.','Post unavailable. It may have been hidden or removed.'));return;}
 if(!visible.length)text('board-status',posts.length?t('불러온 글 중 이 분야의 글이 없습니다. 이전 글 더 보기를 눌러보세요.','No loaded posts match this topic. Try loading previous posts.'):t('아직 글이 없습니다. 첫 이야기를 남겨주세요.','No posts yet. Start the first conversation.'));else text('board-status','');
}
async function loadPosts(more=false){
 if(loading)return;loading=true;const ticket=generation;$('board-more').disabled=$('board-refresh').disabled=true;text('board-status',t('게시판을 불러오는 중…','Loading the board…'));
 try{await secured();if(!more)void refreshNotice();
 const constraints=[orderBy('createdAt','desc'),limit(10)];
 if(tab==='questions')constraints.unshift(where('topic','in',['story','making','character','other']));
 if(tab==='fans'||tab==='news')constraints.unshift(where('topic','==',tab==='fans'?'fan':'notice'));
 if(more&&lastPost)constraints.push(startAfter(lastPost));const result=await boardQuery(constraints,tab!=='latest');if(ticket!==generation)return;posts=more?[...new Map([...posts,...result.docs].map(p=>[p.id,p])).values()]:result.docs;lastPost=result.docs.at(-1);const focused=location.hash.match(/^#post-([A-Za-z0-9_-]{1,128})$/)?.[1];if(focused&&!posts.some(p=>p.id===focused)){const direct=await deadline(getDoc(doc(db,'communityPosts',focused)));if(ticket!==generation)return;if(direct.exists())posts.push(direct);}$('board-more').hidden=result.size<10;renderPosts();if(focused&&!posts.some(p=>p.id===focused))text('board-status',t('글을 찾을 수 없습니다. 숨겨졌거나 삭제된 글일 수 있습니다.','Post unavailable. It may have been hidden or removed.'));if(focused)requestAnimationFrame(()=>document.getElementById('post-'+focused)?.scrollIntoView({block:'start'}));}
 catch(error){if(ticket===generation)text('board-status',failure(error));}finally{loading=false;$('board-more').disabled=$('board-refresh').disabled=false;if(ticket!==generation)loadPosts();}
}
async function publish(event){
 event.preventDefault();if(readOnlyPreview)return;if(writing)return;if(!$('board-form').reportValidity())return;if($('board-website').value)return;
 const nickname=$('board-nickname').value.trim(),title=$('board-title').value.trim(),body=$('board-body').value.trim();
 if(nickname.length<2||title.length<2||body.length<10){text('board-write-status',t('닉네임·제목은 2자, 내용은 10자 이상 적어주세요.','Use at least 2 characters for nickname and title, and 10 for the post.'));return;}
 writing=true;$('board-submit').disabled=true;text('board-write-status',t('게시하는 중… 창을 닫지 마세요.','Publishing… Keep this page open.'));
 try{await secured();if(!auth.currentUser)await deadline(signInAnonymously(auth));const user=auth.currentUser,creator=owner(user),rateRef=doc(db,'communityLimits',user.uid);
 if(!creator){const rate=await deadline(getDoc(rateRef));if(rate.exists()&&Date.now()-rate.data().lastAt.toMillis()<600000)throw Error(t('도배 방지를 위해 이전 글 작성 후 10분 뒤에 게시할 수 있습니다.','To prevent spam, wait 10 minutes after your previous post.'));}
 const ref=doc(collection(db,'communityPosts')),batch=writeBatch(db);batch.set(ref,{nickname:creator?'DRA9ON CINEMA':nickname,title,body,topic:$('hub-kind').value==='qa'?$('board-topic').value:$('hub-kind').value,authorUid:user.uid,official:creator,answer:'',answeredAt:null,createdAt:serverTimestamp(),updatedAt:serverTimestamp()});if(!creator)batch.set(rateRef,{lastAt:serverTimestamp(),lastPostId:ref.id});await deadline(batch.commit());await alerts.post(ref.id);$('board-form').reset();$('hub-kind').dispatchEvent(new Event('change'));location.hash='post-'+ref.id;text('board-write-status',t('게시했습니다. 글과 제작자의 답변은 이 게시판에서 볼 수 있습니다.','Posted. Your post and the creator’s reply appear on this board.'));await loadPosts();}
 catch(error){text('board-write-status',failure(error));}finally{writing=false;$('board-submit').disabled=false;}
}
async function archive(more=false){
 if(!owner(auth.currentUser))return;const ticket=generation;$('board-archive-refresh').disabled=true;
 try{await secured();const constraints=[orderBy('archivedAt','desc'),limit(20)];if(more&&lastArchive)constraints.push(startAfter(lastArchive));const result=await deadline(getDocs(query(collection(db,'communityArchive'),...constraints)));if(ticket!==generation)return;if(!more)$('board-archive').replaceChildren();for(const snapshot of result.docs){const data=snapshot.data();if(data.state!=='hidden')continue;const card=element('article','','qna-card');card.append(element('h3',data.post.title),element('p',data.post.body,'qna-body'));const restore=element('button',t('복원하기','Restore'),'button button-glass'),status=element('p');restore.type='button';restore.disabled=readOnlyPreview;status.setAttribute('role','status');card.append(restore,status);restore.addEventListener('click',async()=>{restore.disabled=true;try{await secured();const publicRef=doc(db,'communityPosts',snapshot.id),current=await deadline(getDoc(publicRef));if(current.exists())throw Error(t('이미 공개된 글입니다. 게시판을 새로고침하세요.','This post is already public. Refresh the board.'));const batch=writeBatch(db);batch.set(publicRef,{...data.post,updatedAt:serverTimestamp()});batch.update(snapshot.ref,{state:'restored'});await deadline(batch.commit());await alerts.changed(snapshot.id);card.remove();resetReports();await loadPosts();text('board-owner-status',t('게시글을 복원했습니다.','Post restored.'));}catch(error){status.textContent=failure(error);}finally{restore.disabled=false;}});$('board-archive').append(card);}lastArchive=result.docs.at(-1);$('board-archive-more').hidden=result.size<20;text('board-owner-status',result.empty?t('보관한 글이 없습니다.','No archived posts.'):'');}
 catch(error){if(ticket===generation)text('board-owner-status',failure(error));}finally{$('board-archive-refresh').disabled=false;}
}
// New categories only. Existing topics always remain in Q&A.
const tabName=k=>$('hub-kind').querySelector('[value="'+k+'"]').textContent;
let tab=$('main').dataset.feed,noticeTicket=0;
const banner=$('hub-official'),originalText=banner.textContent,originalUrl=banner.parentElement.href;
async function boardQuery(constraints,filtered=true){
 const fetch=parts=>deadline(getDocs(query(collection(db,'communityPosts'),...parts)));
 try{return await fetch(constraints)}
 catch(e){
  // Preserve the original newest-first, 10-document board while a composite index is being built.
  if(!filtered||e.code!=='failed-precondition')throw e;
  return fetch(constraints.slice(1));
 }
}
async function refreshNotice(){
 const ticket=++noticeTicket;
 try{
  const {docs}=await boardQuery([where('topic','==','notice'),orderBy('createdAt','desc'),limit(1)]);
  if(ticket!==noticeTicket)return;
  const notice=docs.find(p=>p.data().official&&p.data().topic==='notice');
  banner.textContent=notice?notice.data().title:originalText;
  banner.parentElement.href=notice?'#post-'+notice.id:originalUrl;
 }catch{
  if(ticket===noticeTicket){banner.textContent=originalText;banner.parentElement.href=originalUrl;}
 }
}
function updateHubRole(user){
 const b=$('hub-kind');
 if(!owner(user))b.querySelector('[value=notice]')?.remove();
 else if(!b.querySelector('[value=notice]'))b.add(new Option(t('공지','Notice'),'notice'));
 b.dispatchEvent(new Event('change'));
}
async function exportHub(){
 if(!owner(auth.currentUser)||readOnlyPreview)return;
 const uid=auth.currentUser.uid,button=$('hub-backup');button.disabled=true;
 const out={exportedAt:new Date().toISOString(),communityPosts:[],communityArchive:[]};
 const check=()=>{if(!owner(auth.currentUser)||auth.currentUser.uid!==uid)throw Error('Unauthorized')};
 try{
  for(const [name,key,size] of [['communityPosts','createdAt',10],['communityArchive','archivedAt',20]]){
   let cursor;
   for(;;){
    check();await secured();
    const args=[orderBy(key,'desc'),limit(size)];if(cursor)args.push(startAfter(cursor));
    const page=await deadline(getDocsFromServer(query(collection(db,name),...args)));
    out[name].push(...page.docs.map(s=>({id:s.id,data:s.data()})));
    if(page.size<size)break;
    cursor=page.docs.at(-1);
   }
  }
  check();
  const ids=new Set(out.communityPosts.map(p=>p.id));
  if(ids.size!==out.communityPosts.length||new Set(out.communityArchive.map(p=>p.id)).size!==out.communityArchive.length||
   out.communityArchive.some(p=>!['hidden','restored'].includes(p.data.state)||ids.has(p.id)!==(p.data.state==='restored')))
    throw Error(t('백업 중 자료가 바뀌었습니다. 다시 시도하세요.','The board changed during export. Please retry.'));
  const a=element('a');a.download='lounge-'+Date.now()+'.json';
  a.href=URL.createObjectURL(new Blob([JSON.stringify(out,null,2)],{type:'application/json'}));a.click();
  setTimeout(()=>URL.revokeObjectURL(a.href),30000);
  text('hub-export-state',t('공개 글','Public')+' '+out.communityPosts.length+' · '+t('보관 기록','Archive')+' '+out.communityArchive.length);
 }catch(e){text('hub-export-state',failure(e));}finally{button.disabled=false}
}
$('hub-backup').addEventListener('click',exportHub);
window.addEventListener('hashchange',()=>{
 const current=$('main').dataset.feed;
 if(current===tab)return;
 tab=current;$('board-filter').value='all';generation++;posts=[];lastPost=null;
 $('board-posts').replaceChildren();$('board-more').hidden=true;
 void loadPosts();
});

const message=(ko,en,ja,es)=>({ko,en,ja,es}[lang]||en);
const reasons={
 spam:message('광고·스팸','Spam','スパム','Spam'),
 abuse:message('욕설·괴롭힘','Harassment','嫌がらせ','Acoso'),
 privacy:message('개인정보 노출','Personal information','個人情報','Datos personales'),
 other:message('기타','Other','その他','Otro')
};
function action(label,style='button-glass'){
 const b=element('button',label,'button '+style);b.type='button';return b;
}
const reportStatusByPost=new Map();
function addReport(card,snapshot){
 if(snapshot.data().topic!=='fan'||owner(auth.currentUser))return;
 const box=element('details','','fan-report'),title=element('summary',message('게시글 신고','Report post','投稿を報告','Denunciar publicación'));
 const choose=element('select'),label=message('신고 사유','Reason','理由','Motivo');
 choose.setAttribute('aria-label',label);choose.add(new Option(label,''));
 for(const [k,v] of Object.entries(reasons))choose.add(new Option(v,k));
 const submit=action(message('신고 접수','Submit report','報告する','Enviar denuncia')),status=element('p');
 submit.disabled=true;status.setAttribute('role','status');
 choose.onchange=()=>submit.disabled=readOnlyPreview||!choose.value;
 box.append(title,element('p',message('신고 내용은 운영자만 확인합니다. 확인 전까지 글은 공개됩니다.','Only the moderator sees reports. The post stays public pending review.','報告は管理者のみ確認できます。確認中も投稿は表示されます。','Solo la administración verá la denuncia. La publicación seguirá visible hasta la revisión.')),choose,submit,status);
 card.append(box);
 const prev=reportStatusByPost.get(snapshot.id);
 if(prev){status.textContent=prev;choose.disabled=submit.disabled=true;box.open=true}
 submit.onclick=async()=>{
  if(readOnlyPreview||submit.disabled||!Object.hasOwn(reasons,choose.value))return;
  choose.disabled=submit.disabled=true;
  const id=snapshot.id,reason=choose.value;
  const show=(msg,done)=>{
   if(done)reportStatusByPost.set(id,msg);
   const dst=document.getElementById('post-'+id)?.querySelector('.fan-report')||box;
   dst.open=true;dst.querySelector('[role=status]').textContent=msg;
   const pick=dst.querySelector('select');pick.value=reason;pick.disabled=done;dst.querySelector('button').disabled=done;
  };
  try{
   await secured();if(!auth.currentUser)await deadline(signInAnonymously(auth));
   const uid=auth.currentUser.uid,key=uid+'_'+id,batch=writeBatch(db);
   batch.set(doc(db,'communityReports',key),{postId:id,reason,createdAt:serverTimestamp(),state:'open'});
   batch.set(doc(db,'communityReportLimits',uid),{reportId:key,lastAt:serverTimestamp()});
   await deadline(batch.commit());
   show(message('신고가 접수됐습니다.','Report received.','報告を受け付けました。','Denuncia recibida.'),true);
  }catch(e){show(e.code==='permission-denied'?t('접수하지 못했습니다. 이미 신고한 글이거나 신고 간격이 1분 미만인지 확인하세요.','Unable to submit. Check for duplicates or wait one minute.'):failure(e),false)}
 };
}
const reportPanel=element('section','','report-panel'),reportList=element('div'),reportStatus=element('p');
const reloadReports=action(message('신고 목록 보기','Review reports','報告を見る','Revisar denuncias')),moreReports=action(t('더 보기','Show more'));
reportPanel.id='fan-reports';reportStatus.setAttribute('role','status');
reportPanel.append(element('h3',message('팬 게시판 신고','Fan reports','報告一覧','Denuncias del foro')),reloadReports,reportStatus,reportList,moreReports);
$('board-owner-panel').prepend(reportPanel);moreReports.hidden=true;
let reportCursor,reportEpoch=0;
function resetReports(){
 reportEpoch++;reportCursor=null;moreReports.hidden=true;reportList.replaceChildren();reportStatus.textContent='';reloadReports.disabled=false;
}
async function reviewReports(more=false){
 if(!owner(auth.currentUser))return;
 const n=++reportEpoch;reloadReports.disabled=moreReports.disabled=true;
 try{
  await secured();const options=[where('state','==','open'),orderBy('createdAt','desc'),limit(10)];
  if(more&&reportCursor)options.push(startAfter(reportCursor));
  const rows=await deadline(getDocsFromServer(query(collection(db,'communityReports'),...options)));
  const cards=await Promise.all(rows.docs.map(async report=>{
   const {postId:id,reason,createdAt}=report.data(),ref=doc(db,'communityPosts',id),backup=doc(db,'communityArchive',id);
   const live=await deadline(getDoc(ref)),hidden=!live.exists();
   const saved=hidden?(await deadline(getDoc(backup))).data():null;
   const data=hidden?(saved?.state==='hidden'?saved.post:null):live.data();
   const article=element('article','','qna-card');
   article.append(element('small',reasons[reason]+' · '+date(createdAt)),element('h4',data?.title||t('확인 불가','Unavailable')),element('p',data?.body||'','qna-body'));
   const toggle=action(hidden?t('복원하기','Restore'):t('글 숨기기','Hide post')),resolve=action(t('검토 완료','Mark reviewed')),result=element('p');
   toggle.disabled=readOnlyPreview||data?.topic!=='fan';resolve.disabled=readOnlyPreview;
   article.append(toggle,resolve,result);result.setAttribute('role','status');
   async function change(close){
    if(readOnlyPreview||!owner(auth.currentUser)||!article.isConnected)return;
    if(!close&&!window.confirm(hidden?t('이 글을 다시 공개할까요?','Restore this post?'):t('이 글을 보관함에 숨길까요?','Archive this post?')))return;
    toggle.disabled=resolve.disabled=true;
    try{
     await secured();const batch=writeBatch(db);
     if(close)batch.update(report.ref,{state:'reviewed',reviewedAt:serverTimestamp()});
     else if(hidden){batch.set(ref,{...data,updatedAt:serverTimestamp()});batch.update(backup,{state:'restored'})}
     else{batch.set(backup,{post:data,archivedAt:serverTimestamp(),state:'hidden'});batch.delete(ref)}
     await deadline(batch.commit());
     if(!close){
      void Promise.resolve().then(()=>hidden?alerts.changed(id):alerts.removed(id)).catch(()=>{});
      if(loading)generation++;else await loadPosts();
      await archive();
     }
     await reviewReports();
    }catch(e){result.textContent=failure(e);resolve.disabled=false;toggle.disabled=data?.topic!=='fan'}
   }
   toggle.onclick=()=>change(false);resolve.onclick=()=>change(true);
   return article;
  }));
  if(n!==reportEpoch||!owner(auth.currentUser))return;
  if(!more)reportList.replaceChildren();
  reportList.append(...cards);reportCursor=rows.docs.at(-1);moreReports.hidden=rows.size<10;
  reportStatus.textContent=reportList.childElementCount?t('숨김·복원 후 검토 완료를 누르면 신고 목록에서 빠집니다.','Mark reviewed to remove from this queue.'):t('검토할 신고가 없습니다.','No pending reports.');
 }catch(e){if(n===reportEpoch)reportStatus.textContent=failure(e)}
 finally{if(n===reportEpoch)reloadReports.disabled=moreReports.disabled=false}
}
reloadReports.onclick=()=>reviewReports();moreReports.onclick=()=>reviewReports(true);

async function boot(){
 await setPersistence(auth,browserLocalPersistence);
 $('board-form').addEventListener('submit',publish);
 $('board-submit').disabled=readOnlyPreview;
 $('main').classList.add('fl-ready');
 $('board-filter').addEventListener('change',renderPosts);$('board-more').addEventListener('click',()=>loadPosts(true));$('board-refresh').addEventListener('click',()=>loadPosts());
 window.addEventListener('hashchange',()=>{const id=location.hash.match(/^#post-([A-Za-z0-9_-]{1,128})$/)?.[1];if(id&&!posts.some(p=>p.id===id)){if(loading)generation++;else void loadPosts()}else{if(!loading)renderPosts();if(id)$('board-detail-content').querySelector('h3')?.focus();}});
 $('board-owner-login').addEventListener('click',async()=>{const button=$('board-owner-login');button.disabled=true;text('board-owner-status',t('Google 로그인 창에서 계정을 선택하세요. 창이 열리지 않으면 현재 창에서 로그인을 이용하세요.','Choose your account in the Google window. If it does not open, use Sign in in this tab.'));try{const provider=new GoogleAuthProvider();provider.setCustomParameters({prompt:'select_account'});await deadline(signInWithPopup(auth,provider),30000);}catch(error){text('board-owner-status',failure(error)+t(' 현재 창에서 로그인을 이용하거나 Safari 또는 Chrome에서 열어주세요.',' Use Sign in in this tab, or open the page in Safari or Chrome.'));}finally{button.disabled=false;}});
 $('board-owner-redirect')?.addEventListener('click',async()=>{try{const provider=new GoogleAuthProvider();provider.setCustomParameters({prompt:'select_account'});text('board-owner-status',t('Google 로그인 화면으로 이동합니다.','Opening Google sign-in.'));await signInWithRedirect(auth,provider);}catch(error){text('board-owner-status',failure(error));}});
 getRedirectResult(auth).catch(error=>text('board-owner-status',failure(error)));
 $('board-owner-logout').addEventListener('click',()=>signOut(auth));$('board-archive-refresh').addEventListener('click',()=>archive());$('board-archive-more').addEventListener('click',()=>archive(true));
 onAuthStateChanged(auth,user=>{generation++;resetReports();reportStatusByPost.clear();updateHubRole(user);$('board-owner-panel').hidden=!owner(user);$('board-owner-login').hidden=owner(user);if($('board-owner-redirect'))$('board-owner-redirect').hidden=owner(user);$('board-owner-logout').hidden=!user||user.isAnonymous;$('board-nickname').readOnly=!!owner(user);if(owner(user))$('board-nickname').value='DRA9ON CINEMA';else if($('board-nickname').value==='DRA9ON CINEMA')$('board-nickname').value='';$('board-archive').replaceChildren();void alerts.session();text('board-owner-status',user&&!user.isAnonymous&&!owner(user)?t('이 계정에는 제작자 관리 권한이 없습니다. 닉네임 글쓰기는 가능합니다.','This account has no creator privileges. Nickname posting is still available.'):'');renderPosts();if(!loading)loadPosts();});
}
boot().catch(error=>text('board-status',failure(error)));

