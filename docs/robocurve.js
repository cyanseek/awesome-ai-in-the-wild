(() => {
  'use strict';
  const box = document.getElementById('rc-player');
  if (!box) return;
  const controls = Array.from(document.querySelectorAll('.rc-watch a[data-take]'));
  const plot = document.querySelector('.rc-score');
  const prev = document.querySelector('#rc-close');
  const status = document.querySelector('#rc-which');
  const error = box.querySelector('.rerror');
  const film = box.querySelector('.rfilm');
  const external = document.querySelector('#rc-out');
  const log = document.querySelector('#rc-log');
  const share = document.querySelector('.rc-evidence .shareclip');
  const translate = document.querySelector('header a[lang]');
  const base = translate.href.split(/[?#]/)[0];
  const chinese = document.documentElement.lang.startsWith('zh');
  let link = null;
  let movie = null;

  function update() {
    const suffix = (link ? '?watch=' + link.dataset.take : '') + location.hash;
    translate.href = base + suffix;
    share.href = share.href.split(/[?#]/)[0] + suffix;
    if (location.protocol !== 'file:') history.replaceState(null, '', location.pathname + suffix);
  }
  function closeMovie() {
    if (movie) {
      movie.pause();
      movie.removeAttribute('src');
      movie.load();
      movie.remove();
      movie = null;
    }
    controls.forEach(c => c.removeAttribute('aria-current'));
    error.hidden = box.hidden = true;
    plot.hidden = false;
  }
  function play(control, clicked) {
    clearTriple();
    closeMovie();
    link = control;
    const url = new URL(link.href);
    if (!['runs.robocurve.org', 'robocurve.org', 'openai.robocurve.org'].includes(url.hostname) || url.protocol !== 'https:') return;
    link.setAttribute('aria-current','true');
    external.href = link.href;
    log.href = link.dataset.log;
    status.textContent = link.textContent;
    plot.hidden = true;
    box.hidden = false;
    const v = document.createElement('video');
    movie = v;
    v.controls = true;
    v.playsInline = true;
    v.muted = true;
    v.setAttribute('aria-label', 'Robocurve · ' + link.textContent);
    v.preload = 'metadata';
    v.addEventListener('error', () => {
      if (movie === v && v.hasAttribute('src')) error.hidden = false;
    });
    v.src = url.href;
    film.append(v);
    update();
    v.play().catch(() => {
      if (movie === v && !v.error) status.textContent = chinese ? '按播放查看' : 'Press play';
    });
    if (clicked && box.getBoundingClientRect().bottom > window.innerHeight) {
      box.scrollIntoView({block:'nearest'});
    }
  }
  controls.forEach(c => c.addEventListener('click', ev => {
    if (ev.ctrlKey || ev.metaKey || ev.shiftKey || ev.altKey || ev.button !== 0) return;
    ev.preventDefault();
    play(c,true);
  }));
  prev.addEventListener('click', () => {
    const prior = link;
    closeMovie();
    link = null;
    update();
    prior?.focus({preventScroll:true});
  });
  const triple = document.getElementById('trio');
  const mode = document.querySelector('button[data-take="trio"]');
  let stopTriple = null;
  function clearTriple() {
    if (stopTriple) stopTriple();
    stopTriple = null;
  }
  function startTriple(clicked) {
    clearTriple();
    closeMovie();
    link = mode;
    mode.setAttribute('aria-current','true');
    update();
    triple.hidden = false;
    const panel = triple.querySelector('.r-screen');
    const playButton = triple.querySelector('#trip-play');
    const slider = triple.querySelector('#trip-time');
    const note = triple.querySelector('#trip-note');
    const label = triple.querySelector('#trip-count');
    const items = [];
    const usable = () => items.filter(({failed})=>!failed);
    let active = false, running = true, destroyed = false, frame = 0;
    let time = 0, last = 0, pending = 0;
    function paint(t) {
      time = Math.min(15,Math.max(t,0));
      slider.value = time;
      const display = time.toFixed(1)+' / 15 s';
      if (display !== label.value) label.value = display;
    }
    function seek() {
      for (const {v,start} of usable()) {
        if (v.readyState && Math.abs(v.currentTime - start - time) > 0.04) v.currentTime = start + time;
      }
    }
    function button() {
      playButton.textContent = running ? (chinese?'暂停':'Pause') :
        time >= 15 ? (chinese?'重播':'Replay') : (chinese?'继续':'Play');
    }
    function pause() {
      active = false;
      for (const {v} of items) {
        v.pause();
        v.playbackRate = 1;
      }
    }
    function advance() {
      if (destroyed || !running) return;
      const now = performance.now();
      const group = usable();
      if (!group.length) return;
      const ready = group.every(({v})=>v.readyState>=2);
      if (ready && !active) {
        active = true;
        if (group.length === items.length) note.textContent = '';
        last = now;
        for (const {v} of group) v.play().catch(() => {
          if (destroyed || !running || !active || v.error || v.hidden) return;
          running = false;
          pause();
          button();
          note.textContent = chinese?'按继续重试，或打开单条原片。':'Press play again or open an individual run.';
        });
      }
      if (active && !ready) pause();
      if (active && ready) {
        const slowest = Math.min(...group.map(({v,start})=>v.currentTime-start));
        if (slowest >= 15) {
          pause();
          paint(15);
          seek();
          running = false;
          button();
          return;
        }
        if (now-last>=55) {
          paint(slowest);
          last = now;
          for(const {v,start} of group) {
            const drift=v.currentTime-start-slowest;
            if(drift>.45 && !v.seeking) v.currentTime=start+time;
            else v.playbackRate=drift > .12 ? .92 : 1;
          }
        }
      }
      frame = requestAnimationFrame(advance);
    }
    function fail({target}) {
      const item = items.find(({v})=>target===v);
      if (destroyed || !item || item.failed) return;
      item.failed = true;
      item.v.pause();
      item.v.hidden = true;
      item.v.removeAttribute('src');
      item.v.load();
      item.message.hidden = false;
      note.textContent = chinese?'缺失的录像可从原站查看。':'Use the source links for unavailable footage.';
      if (usable().length === 0) {
        running = false;
        pause();
        button();
        playButton.disabled = slider.disabled = true;
      }
    }
    for (const control of controls.slice(0,3)) {
      const src = new URL(control.href);
      const start = Number(src.hash.split('=')[1]);
      const fig = document.createElement('figure');
      const cap = document.createElement('figcaption');
      const a = document.createElement('a');
      a.textContent = control.textContent+' ↗';
      a.href = src.href;
      a.rel = 'noreferrer';
      const timestamp = document.createElement('time');
      timestamp.textContent = Math.floor(start/60)+':'+String(start%60).padStart(2,'0');
      if (control.dataset.take==='b1') fig.className='miss';
      cap.append(a,timestamp);
      const v = document.createElement('video');
      v.setAttribute('aria-label',control.textContent);
      v.muted = v.playsInline = true;
      v.preload = 'auto';
      const message = document.createElement('a');
      message.className = 'r-unavailable';
      message.href = src.href;
      message.rel = 'noreferrer';
      message.textContent = chinese ? '加载失败，打开原片 ↗' : 'Open original ↗';
      message.hidden = true;
      items.push({v,start,message,failed:false});
      v.addEventListener('loadedmetadata',()=>{if(!destroyed) v.currentTime=start+time;});
      v.addEventListener('error',fail);
      v.src = src.href;
      fig.append(cap,v,message);
      panel.append(fig);
    }
    playButton.disabled = slider.disabled = false;
    const startup = setTimeout(() => {
      if (destroyed || active) return;
      for (const {v} of usable()) if (v.readyState < 2) fail({target:v});
    }, 12000);
    paint(0);
    button();
    note.textContent = chinese?'正在连接原片…':'Connecting to the originals…';
    playButton.onclick = ()=>{
      cancelAnimationFrame(frame);
      if (running) {
        running = false;
        pause();
      } else {
        if (time>=14.99) paint(0);
        seek();
        running = true;
        advance();
      }
      button();
    };
    slider.oninput = ()=>{
      cancelAnimationFrame(frame);
      running = false;
      pause();
      paint(Number(slider.value));
      button();
      cancelAnimationFrame(pending);
      pending = requestAnimationFrame(seek);
    };
    const exit = triple.querySelector('#trip-close');
    exit.onclick = ()=>{
      clearTriple();
      link = null;
      update();
      mode.focus();
    };
    stopTriple = ()=>{
      clearTimeout(startup);
      destroyed = true;
      cancelAnimationFrame(frame);
      cancelAnimationFrame(pending);
      pause();
      for(const {v} of items) {
        v.removeEventListener('error',fail);
        v.removeAttribute('src');
        v.load();
      }
      panel.replaceChildren();
      playButton.onclick = exit.onclick = slider.oninput = null;
      triple.hidden = true;
      mode.removeAttribute('aria-current');
    };
    advance();
    if (clicked || triple.getBoundingClientRect().bottom > innerHeight) {
      triple.scrollIntoView({block:clicked?'center':'nearest'});
    }
  }
  if(mode){
    mode.hidden=false;
    mode.addEventListener('click',()=>startTriple(true));
  }
  const target = new URLSearchParams(location.search).get('watch');
  const selected = target === 'trio' && mode ? mode : controls.find(a => a.dataset.take === target);
  if (selected && !matchMedia('(prefers-reduced-motion: reduce)').matches && !navigator.connection?.saveData) {
    if (selected === mode) startTriple(false);
    else play(selected,false);
  } else if (selected) {
    link = selected;
    link.setAttribute('aria-current','true');
    update();
  }
  window.addEventListener('hashchange', update);
})();
