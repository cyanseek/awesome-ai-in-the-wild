(() => {
  'use strict';
  const $ = s => document.querySelector(s);
  const all = s => Array.from(document.querySelectorAll(s));
  const zh = document.documentElement.lang.startsWith('zh');
  const langLink = $('header [lang]');
  const tools = $('#tools');
  const watch = $('#watch');
  const langHref = langLink.href;
  const episodes = all('[data-episode]');
  const first = episodes[0]?.dataset.episode;
  let active = first;
  let destination = new URLSearchParams(location.search);
  const updateUrl = (write) => {
    const suffix = destination.size ? '?' + destination : '';
    langLink.href = langHref + suffix + location.hash;
    if (write && location.protocol !== 'file:') history.replaceState(null,'',location.pathname + suffix + location.hash);
  };
  const stop = (row) => {
    row.querySelector('video')?.pause();
    row.querySelector('iframe')?.remove();
  };
  const conservative = () => matchMedia('(prefers-reduced-motion: reduce)').matches || navigator.connection?.saveData;
  function showClip(requested, interact = false) {
    if (!watch) return;
    active = episodes.some(row => row.dataset.episode === requested) ? requested : first;
    const row = episodes.find(row => row.dataset.episode === active);
    const player = row.querySelector('.projector');
    episodes.forEach(el => {
      el.hidden = el !== row;
      if (el.hidden || watch.hidden) stop(el);
    });
    all('.reelnav a').forEach(a => {
      const current = (tools && {miss: 'dice', poets: 'typing'}[active]) || active;
      a.setAttribute('aria-current',String(a.dataset.show === current));
    });
    if (watch.hidden) return;
    if (player.dataset.player) {
      if (player.querySelector('iframe') || (!interact && (!requested || conservative()))) return;
      const frame = document.createElement('iframe');
      frame.title = player.dataset.label;
      frame.allow = 'autoplay; fullscreen; picture-in-picture';
      frame.allowFullscreen = true;
      frame.setAttribute('credentialless','');
      frame.referrerPolicy = 'no-referrer';
      frame.src = player.dataset.player;
      player.append(frame);
    } else if (interact || !conservative()) {
      player.querySelector('video').play().catch(() => {});
    }
  }
  if (watch) {
    watch.addEventListener('click',event => {
      const a = event.target.closest('a[data-show],a.playlink');
      if (!a || event.ctrlKey || event.shiftKey || event.metaKey || event.altKey) return;
      event.preventDefault();
      const fromPanel = a.matches('.playlink, .sources a');
      showClip(a.dataset.show || active, true);
      destination.set('clip',active);
      updateUrl(true);
      if (fromPanel) {
        const caption = watch.querySelector('.episode:not([hidden]) h2');
        caption.tabIndex = -1;
        caption.focus({preventScroll:true});
      }
    });
    if (!tools) {
      const openSingle = () => {
        destination = new URLSearchParams(location.search);
        showClip(destination.get('clip'));
        updateUrl(false);
      };
      addEventListener('popstate',openSingle);
      openSingle();
    }
  }
  if (tools) {
    const q = $('#q');
    const cards = all('article');
    const buttons = all('[data-filter]');
    const headlines = all('.robot-story');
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
      headlines.forEach(h => { h.hidden = Boolean(filter || q.value.trim()); });
      const p = new URLSearchParams();
      if (filter) p.set('filter',filter);
      if (q.value.trim()) p.set('q',q.value.trim());
      if (watch) {
        const wasHidden = watch.hidden;
        watch.hidden = Boolean(filter || q.value.trim());
        if (watch.hidden) episodes.forEach(stop);
        else if (!sync || wasHidden) {
          const clip = sync ? null : new URLSearchParams(location.search).get('clip');
          showClip(clip);
          if (clip && clip === active) p.set('clip',active);
        } else if (active && active !== first) p.set('clip',active);
      }
      destination = p;
      updateUrl(sync);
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
  if ($('#picker')) {
    const buttons = all('.toggle');
    const langBase = langLink.href;
    const columns = buttons.map(b => all('table [data-col="'+b.dataset.col+'"]'));
    const initial = buttons.slice(0,4).map(b => b.dataset.col);
    let selected = new Set();
    function draw(update = true) {
      if (!selected.size) selected = new Set(initial);
      buttons.forEach((b,i) => {
        const yes = selected.has(b.dataset.col);
        b.setAttribute('aria-pressed',String(yes));
        b.disabled = yes && selected.size === 1;
        columns[i].forEach(c => { c.hidden = !yes; });
      });
      const cols = Array.from(selected).sort().join(',');
      const q = cols === initial.join(',') ? '' : '?models=' + cols;
      langLink.href = langBase + q + location.hash;
      if (update && location.protocol !== 'file:') history.replaceState(null,'',location.pathname+q+location.hash);
    }
    function readBoard() {
      const ids = (new URLSearchParams(location.search).get('models') || '').split(',');
      selected = new Set(ids.filter(id => buttons.some(b => b.dataset.col===id)));
      draw(false);
    }
    buttons.forEach(b=>b.addEventListener('click',()=>{
      const id=b.dataset.col;
      if (selected.has(id)) selected.delete(id); else selected.add(id);
      draw();
      if (selected.has(id)) {
        const cell = columns[Number(id)][0];
        const pane = $('.scroller');
        const delta = cell.getBoundingClientRect().right - pane.getBoundingClientRect().right;
        if (delta>0) pane.scrollLeft += delta+5;
        else if (cell.offsetLeft < pane.scrollLeft + $('thead th').offsetWidth) pane.scrollLeft=0;
      }
    }));
    $('#allmodels').addEventListener('click',()=>{selected=new Set(buttons.map(b=>b.dataset.col));draw();});
    $('#resetmodels').addEventListener('click',()=>{selected.clear();draw();$('.scroller').scrollLeft=0;});
    window.addEventListener('popstate',readBoard);
    window.addEventListener('hashchange',()=>{langLink.href=langBase+location.search+location.hash;});
    readBoard();
    $('#picker').hidden = false;
  }
  let timer;
  all('.perma, .shareclip').forEach(a => a.addEventListener('click', async ev => {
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
