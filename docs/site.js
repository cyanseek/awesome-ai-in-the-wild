(() => {
  'use strict';
  const $ = s => document.querySelector(s);
  const all = s => Array.from(document.querySelectorAll(s));
  const zh = document.documentElement.lang.startsWith('zh');
  const langLink = $('header [lang]');
  const tools = $('#tools');
  if (tools) {
    const q = $('#q');
    const cards = all('article');
    const buttons = all('[data-filter]');
    const langBase = langLink.href;
    let filter = '';
    const render = (sync = true) => {
      const words = q.value.toLowerCase().trim().split(/\s+/);
      let count = 0;
      cards.forEach(card => {
        const {cat,kind,model,q:body} = card.dataset;
        const match = !filter || filter === cat || filter === kind || model.includes(filter);
        card.hidden = !match || !words.every(w => body.includes(w));
        if (!card.hidden) count++;
      });
      buttons.forEach(b => b.setAttribute('aria-pressed', String(filter === b.dataset.filter)));
      $('#total').textContent = count;
      $('#empty').hidden = !!count;
      const p = new URLSearchParams();
      if (filter) p.set('filter',filter);
      if (q.value.trim()) p.set('q',q.value.trim());
      const search = p.toString() ? '?' + p : '';
      langLink.href = langBase + search;
      if (sync && location.protocol !== 'file:') history.replaceState(null,'',location.pathname + search);
    };
    const read = () => {
      const p = new URLSearchParams(location.search);
      filter = buttons.some(b => b.dataset.filter === p.get('filter')) ? p.get('filter') : '';
      q.value = p.get('q') || '';
      render(false);
    };
    buttons.forEach(b => b.addEventListener('click', () => {
      filter = filter === b.dataset.filter ? '' : b.dataset.filter;
      if (!b.dataset.filter) q.value = '';
      render();
    }));
    q.addEventListener('input', () => render());
    window.addEventListener('popstate', read);
    read();
    tools.hidden = false;
  }
  let timer;
  all('.perma').forEach(a => a.addEventListener('click', async ev => {
    if (!navigator.clipboard || ev.ctrlKey || ev.metaKey || ev.shiftKey || ev.altKey) return;
    ev.preventDefault();
    try {
      await navigator.clipboard.writeText(a.href);
      const notice = $('#notice');
      notice.hidden = false;
      notice.textContent = zh ? '已复制这条结果的链接' : 'Link copied';
      clearTimeout(timer);
      timer = setTimeout(() => { notice.hidden = true; }, 1800);
    } catch { location.assign(a.href); }
  }));
})();
