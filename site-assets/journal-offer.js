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
    dialog.showModal();
  }, 1000);
  for (const event of ['pointerdown','keydown','wheel','pagehide','hashchange']) {
    window.addEventListener(event, cancel, { capture: true, passive: true, signal: pending.signal });
  }
})();
