(() => {
  'use strict';
  const form = document.querySelector('#lecture-form');
  if (!form) return;
  const status = document.querySelector('#lecture-status');
  const retry = document.querySelector('#lecture-retry');
  const submit = form.querySelector('[type=submit]');
  const box = document.querySelector('#lecture-check');
  let widget, loading = false, busy = false, token = '';
  let requestId = crypto.randomUUID();
  const report = (message, error = true) => {
    status.textContent = message;
    status.dataset.error = String(error);
  };
  function unavailable() {
    token = '';
    status.dataset.check = '1';
    retry.hidden = false;
    report('보안 확인을 완료할 수 없습니다. 연결을 확인하고 다시 시도해 주세요.');
  }
  function loadCheck() {
    if (loading || widget !== undefined || form.hidden) return;
    loading = true;
    retry.hidden = true;
    function render() {
      loading = false;
      try {
        widget = window.turnstile.render(box, {
          sitekey: form.dataset.sitekey, action: 'lecture', language: 'ko',
          size: form.clientWidth < 300 ? 'compact' : 'flexible',
          callback(value) {
            token = value;
            retry.hidden = true;
            if (status.dataset.check === '1') report('', false);
          },
          'expired-callback'() { token = ''; window.turnstile.reset(widget); },
          'error-callback': unavailable, 'timeout-callback': unavailable
        });
      } catch { unavailable(); }
    }
    if (window.turnstile) return render();
    const script = document.createElement('script');
    script.src = 'https://challenges.cloudflare.com/turnstile/v0/api.js?render=explicit';
    script.onload = render;
    script.onerror = () => { loading = false; script.remove(); unavailable(); };
    document.head.append(script);
  }
  retry.onclick = () => {
    if (widget !== undefined) window.turnstile.remove(widget);
    widget = undefined;
    status.dataset.check = '1';
    loadCheck();
  };
  form.addEventListener('focusin', loadCheck);
  form.addEventListener('input', e => {
    if (e.target.name === 'cf-turnstile-response') return;
    requestId = crypto.randomUUID();
    e.target.setCustomValidity('');
  });
  submit.disabled = false;
  form.addEventListener('submit', async e => {
    e.preventDefault();
    if (busy || form.hidden || !form.reportValidity()) return;
    for (const name of ['name','topic']) {
      const field = form.elements.namedItem(name);
      if (!field.value.trim()) {
        field.setCustomValidity('내용을 입력해 주세요.');
        field.reportValidity();
        return;
      }
    }
    if (!token) {
      status.dataset.check = '1';
      report('보안 확인을 완료한 뒤 다시 눌러 주세요.');
      loadCheck();
      return;
    }
    const data = Object.fromEntries(new FormData(form));
    delete data['cf-turnstile-response'];
    data.consent = form.elements.consent.checked;
    Object.assign(data, {token, requestId});
    status.dataset.check = '0';
    busy = true;
    form.inert = true;
    submit.disabled = true;
    report('문의를 보내고 있습니다.', false);
    try {
      const response = await fetch(form.dataset.endpoint, {
        method:'POST', headers:{'Content-Type':'application/json'},
        body:JSON.stringify(data), credentials:'omit', referrerPolicy:'no-referrer',
        signal:AbortSignal.timeout(25000)
      });
      const result = await response.json();
      if (!response.ok || !result.ok) {
        report(({400:'입력 항목을 확인해 주세요.',403:'보안 확인을 다시 진행해 주세요.',
          429:'요청이 많습니다. 잠시 후 다시 시도해 주세요.'})[response.status] ||
          '접수하지 못했습니다. 잠시 후 다시 시도해 주세요.');
        return;
      }
      form.hidden = true;
      form.reset();
      report('문의가 접수되었습니다. 입력하신 이메일로 답변드리겠습니다.', false);
      status.focus();
    } catch {
      report('접수 여부를 확인하지 못했습니다. 입력 내용을 그대로 두고 다시 시도해 주세요.');
    } finally {
      token = '';
      busy = form.inert = submit.disabled = false;
      if (!form.hidden && widget !== undefined) window.turnstile.reset(widget);
    }
  });
})();
