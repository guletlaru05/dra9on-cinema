(() => {
  const $ = selector => document.querySelector(selector);
  const all = selector => [...document.querySelectorAll(selector)];
  const film = $('.pn-film'), reel = $('.pn-film video'), shots = all('.pn-shots button');
  const stage = $('.pn-screen'), clip = $('.pn-screen video'), tabs = all('.pn-tabs button');
  const panels = all('.pn-panels [role=tabpanel]'), browse = all('.pn-browse button');
  const seek = $('.pn-transport input'), expand = $('.pn-expand');
  const motion = matchMedia('(prefers-reduced-motion: reduce)');
  const restricted = () => motion.matches || Boolean(navigator.connection?.saveData);
  const two = n => String(n).padStart(2,'0');
  const play = 'M6 3l14 9-14 9z', pause = 'M6 4h4v16H6zm8 0h4v16h-4z';
  let chapter = 0, shot = 0;
  function state(video, container, controls, name) {
    let visible = false, stopped = restricted();
    function draw(){
      for (const button of controls) {
        button.setAttribute('aria-label',name+(video.paused?' 재생':' 일시정지'));
        button.querySelector('path').setAttribute('d',video.paused?play:pause);
      }
      container.classList.toggle('is-playing',!video.paused);
    }
    function sync(){
      if (!visible || stopped || document.hidden) {video.pause();return;}
      if (!video.hasAttribute('src')) video.src = video.dataset.pending;
      video.play().catch(draw);
    }
    function toggle(){
      stopped = !video.paused;
      if (!stopped) visible = true;
      sync();
    }
    function load(url, manual=false){
      video.pause();
      if (manual) stopped = false;
      video.dataset.pending = url;
      if (video.hasAttribute('src') && visible && !stopped && !document.hidden) {
        video.src=url;
      } else if (video.hasAttribute('src')) {
        video.removeAttribute('src');
        video.load();
      }
      sync();
    }
    for (const btn of controls) btn.addEventListener('click',toggle);
    video.addEventListener('playing', () => {video.removeAttribute('poster');draw()});
    video.addEventListener('pause', draw);
    video.addEventListener('error',draw);
    document.addEventListener('visibilitychange',sync);
    motion.addEventListener('change',()=>{stopped=restricted();sync()});
    if ('IntersectionObserver' in window) {
      new IntersectionObserver(([entry])=>{
        visible = entry.intersectionRatio >= 0.25;
        sync();
      },{threshold:[0,0.25]}).observe(container);
    } else visible = true;
    draw();
    return {load, toggle};
  }
  const bg=state(reel,film,[$('.pn-toggle')],'배경 영상');
  const scene=state(clip,stage,[$('.pn-clip-toggle'),$('.pn-center')],'장면');
  function changeShot(index,manual=false){
    shot=(index+shots.length)%shots.length;
    shots.forEach((b,i)=>{
      b.setAttribute('aria-pressed',String(i===shot));
      b.style.setProperty('--progress',i<shot?'100%':'0%');
    });
    $('.pn-reel b').textContent=shots[shot].dataset.episode;
    bg.load(shots[shot].dataset.src,manual);
  }
  shots.forEach((b,i)=>b.addEventListener('click',()=>changeShot(i,true)));
  reel.addEventListener('ended',()=>changeShot(shot+1));
  reel.addEventListener('timeupdate',()=>{
    if (reel.duration) shots[shot].style.setProperty('--progress',100*reel.currentTime/reel.duration+'%');
  });
  changeShot(0);
  function progress(){
    const value = clip.duration ? 100*clip.currentTime/clip.duration : 0;
    seek.value = value;
    seek.style.setProperty('--position',value+'%');
    $('.pn-transport output').textContent='0:'+two(Math.floor(clip.currentTime));
  }
  function choose(n,manual=true,focus=false){
    chapter=(n+tabs.length)%tabs.length;
    tabs.forEach((t,i)=>{
      t.setAttribute('aria-selected',String(i===chapter));
      t.tabIndex=i===chapter?0:-1;
      panels[i].hidden=i!==chapter;
    });
    const tab=tabs[chapter];
    if(focus)tab.focus({preventScroll:true});
    $('.pn-browse b').textContent=two(chapter+1);
    $('.pn-ep').textContent='EP. '+tab.dataset.episode;
    clip.setAttribute('aria-label',Number(tab.dataset.episode)+'화 장면');
    scene.load(tab.dataset.src,manual);
    progress();
  }
  tabs.forEach((t,i)=>{
    t.addEventListener('click',()=>choose(i));
    t.addEventListener('keydown',e=>{
      const target = {ArrowDown:i+1,ArrowRight:i+1,ArrowUp:i-1,ArrowLeft:i-1,Home:0,End:tabs.length-1}[e.key];
      if(target!==undefined){e.preventDefault();choose(target,true,true)}
    });
  });
  browse.forEach((b,i)=>b.addEventListener('click',()=>choose(chapter+(i?1:-1))));
  choose(0,false);
  clip.addEventListener('timeupdate',progress);
  clip.addEventListener('loadedmetadata',progress);
  seek.addEventListener('input',()=>{
    if (clip.duration) {clip.currentTime=clip.duration*seek.value/100;progress()}
  });
  clip.addEventListener('click',scene.toggle);
  let start;
  stage.addEventListener('touchstart',e=>{start=e.touches[0]}, {passive:true});
  stage.addEventListener('touchend',e=>{
    if(!start)return;
    const dx=e.changedTouches[0].clientX-start.clientX,dy=e.changedTouches[0].clientY-start.clientY;
    if(Math.abs(dx)>48 && Math.abs(dx)>Math.abs(dy)*1.5)choose(chapter+(dx<0?1:-1));
    start=null;
  }, {passive:true});
  if(!clip.requestFullscreen && !clip.webkitEnterFullscreen) expand.hidden=true;
  expand.addEventListener('click', async ()=>{
    if(!clip.hasAttribute('src'))scene.toggle();
    try{
      if(clip.requestFullscreen)await clip.requestFullscreen();
      else clip.webkitEnterFullscreen();
    } catch {clip.controls=true}
  });
  document.addEventListener('fullscreenchange',()=>{clip.controls=document.fullscreenElement===clip});
  const drafts=all('.pn-drafts button'),lines=all('.pn-script blockquote');
  drafts.forEach((b,i)=>b.addEventListener('click',()=>{
    drafts.forEach((btn,j)=>{
      btn.setAttribute('aria-pressed',String(i===j));
      lines[j].hidden=i!==j;
    });
  }));
  const staging=$('.pn-staging'), steps=all('.pn-choices button'), captions=all('#pn-blocking > div');
  steps.forEach((button,index)=>button.addEventListener('click',()=>{
    staging.dataset.step=String(index);
    steps.forEach((option,i)=>{
      option.setAttribute('aria-pressed',String(index===i));
      captions[i].hidden=index!==i;
    });
  }));
  const links=all('.pn-jump a');
  const sections=links.filter(a=>a.hash!=='#overview');
  function track(){
    const end=window.scrollY+innerHeight>=document.documentElement.scrollHeight-3;
    const current=end?sections[sections.length-1]:[...sections].reverse().find(a=>$(a.hash).getBoundingClientRect().top<=innerHeight*.44);
    for(const a of links){
      if(a===current)a.setAttribute('aria-current','location');
      else a.removeAttribute('aria-current');
    }
  }
  window.addEventListener('scroll',track,{passive:true});
  window.addEventListener('resize',track);
  track();
})();
