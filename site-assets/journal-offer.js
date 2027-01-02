(() => {
  const dialog = document.querySelector('#journal-offer');
  if (!dialog?.showModal || location.hash) return;
  const key = 'd9:inspector-journal:launch';
  const today = () => new Date().toDateString();
  function seen() {
    try { if (localStorage.getItem(key) === today()) return true; } catch {}
    try { return sessionStorage.getItem(key) === today(); } catch { return false; }
  }
  if (seen()) return;

  const pending = new AbortController();
  const cancel = () => {
    clearTimeout(timer);
    pending.abort();
  };
  const timer = setTimeout(() => {
    cancel();
    if (seen() || document.hidden || location.hash || window.scrollY > 12 ||
        document.querySelector('dialog[open], [aria-modal="true"]:not([hidden]):not(dialog), :is(input,textarea,select):focus')) return;
    // A reload is not a dismissal. Save the choice before following the link.
    const dismissed = () => {
      try { sessionStorage.setItem(key, today()); } catch {}
    };
    const close = () => { dismissed(); dialog.close(); };
    dialog.addEventListener('cancel', dismissed);
    for (const el of dialog.querySelectorAll('.jo-close,.jo-x,.jo-link')) el.addEventListener('click', close);
    dialog.querySelector('.jo-hide').addEventListener('click', () => {
      try { localStorage.setItem(key, today()); } catch {}
      close();
    });
    dialog.addEventListener('click', event => {
      if (event.target !== dialog) return;
      const r = dialog.getBoundingClientRect();
      if (event.clientX < r.left || event.clientX > r.right ||
          event.clientY < r.top || event.clientY > r.bottom) close();
    });
    const deck = dialog.querySelector('.jo-deck');
    const slides = [...deck.querySelectorAll('.jo-slide')];
    const count = dialog.querySelector('.jo-count span');
    let current = 0;
    function turn(step) {
      const old = slides[current];
      const retainFocus = old.contains(document.activeElement);
      current = (current + step + slides.length) % slides.length;
      const active = slides[current];
      old.inert = true;
      old.setAttribute('aria-hidden', 'true');
      active.inert = false;
      active.removeAttribute('aria-hidden');
      count.textContent = String(current + 1).padStart(2, '0');
      if (retainFocus) active.querySelector('a').focus({preventScroll:true});
    }
    dialog.querySelector('.jo-prev').addEventListener('click', () => turn(-1));
    dialog.querySelector('.jo-next').addEventListener('click', () => turn(1));
    dialog.addEventListener('keydown', e => {
      if (e.altKey || e.ctrlKey || e.metaKey || !['ArrowLeft','ArrowRight'].includes(e.key)) return;
      e.preventDefault();
      e.stopPropagation();
      turn(e.key === 'ArrowRight' ? 1 : -1);
    });
    let start;
    deck.addEventListener('touchstart', e => {
      start = e.touches.length === 1 ? e.touches[0] : null;
    }, {passive:true});
    deck.addEventListener('touchcancel', () => { start = null; });
    deck.addEventListener('touchend', e => {
      if (!start) return;
      const end = e.changedTouches[0];
      const dx = end.clientX - start.clientX;
      const dy = end.clientY - start.clientY;
      start = null;
      if (Math.abs(dx) > 48 && Math.abs(dx) > 1.5 * Math.abs(dy)) turn(dx < 0 ? 1 : -1);
    }, {passive:true});
    dialog.showModal();
  }, 1000);
  for (const event of ['pointerdown','keydown','wheel','pagehide','hashchange']) {
    window.addEventListener(event, cancel, { capture: true, passive: true, signal: pending.signal });
  }
})();
