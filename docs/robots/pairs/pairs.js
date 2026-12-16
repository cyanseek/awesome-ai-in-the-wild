(() => {
  'use strict';
  const $ = selector => document.querySelector(selector);
  const all = selector => Array.from(document.querySelectorAll(selector));
  const tasks = $('#task'), pairs = $('#pair');
  const lang = $('header [lang]');
  const other = lang.getAttribute('href') + (location.protocol === 'file:' ? 'index.html' : '');
  const filters = all('.filters button');
  const cards = new Map(all('.score').map(el => [el.dataset.key, el]));
  const byTask = new Map(Array.from(tasks.options, option => [option.value, []]));
  const comparisons = all('.results a').map(link => {
    const params = new URL(link.href).searchParams;
    const task = params.get('task'), models = params.get('models');
    const entry = {link, task, models, scores: models.split(',').map(i => cards.get(task + '-' + i))};
    byTask.get(task).push(entry);
    return entry;
  });
  const initial = comparisons[0];
  let current;

  function filter(kind) {
    filters.forEach(button => button.setAttribute('aria-pressed', String(button.dataset.kind === kind)));
    comparisons.forEach(({link}) => { link.hidden = link.dataset.kind !== kind; });
    $('.results').scrollTop = 0;
  }

  function rates(id, row) {
    const values = row.dataset.rates.split(' ');
    all(id + ' td').forEach((cell, i) => { cell.textContent = values[i]; });
  }

  function shortName(card) {
    return card.querySelector('h3').textContent.replace(/^Claude |^Gemini 4 |^GPT-/, '');
  }

  function render(entry) {
    const {link, task, scores} = entry;
    const kind = link.dataset.kind;
    if (current?.task !== task) {
      tasks.value = task;
      const option = tasks.selectedOptions[0];
      $('#taskName').textContent = option.text;
      $('#context').textContent = option.dataset.info;
      rates('#taskRow', option);
      const group = byTask.get(task);
      pairs.replaceChildren(...group.map((item, i) => new Option(item.scores.map(shortName).join(' · '), i)));
      const models = new Set(group.flatMap(item => item.models.split(',')));
      $('#matrix').href = '../?models=' + [...models].join(',') + '#' + task;
    }
    pairs.selectedIndex = byTask.get(task).indexOf(entry);
    current?.link.removeAttribute('aria-current');
    link.setAttribute('aria-current', 'true');
    $('#outcome').textContent = filters.find(b => b.dataset.kind === kind).firstChild.textContent.trim();
    all('.score:not([hidden])').forEach(el => { el.hidden = true; });
    scores.forEach(el => { el.hidden = false; });
    for (const cls of ['.mean', '.full']) {
      const metrics = scores.map(el => el.querySelector(cls));
      const values = metrics.map(el => parseFloat(el.querySelector('b')?.textContent || el.querySelector('strong').textContent));
      metrics.forEach((el, i) => el.classList.toggle('higher', values[i] > values[1-i]));
    }
    rates('#pairRow', link);
    lang.href = other + link.search;
    if (location.protocol === 'file:') $('#matrix').href = '../index.html' + $('#matrix').search + '#' + task;
    $('.shareclip').href = link.href;
    current = entry;
  }

  function read() {
    const params = new URLSearchParams(location.search);
    const group = byTask.get(params.get('task')) || [initial];
    const models = params.get('models') || '';
    const reverse = models.split(',').reverse().join(',');
    const entry = group.find(row => row.models === models || row.models === reverse) || group[0];
    render(entry);
    filter(entry.link.dataset.kind);
  }

  function choose(entry) {
    if (entry !== current) {
      if (location.protocol === 'file:') return location.assign(entry.link.href);
      history.pushState(null, '', entry.link.search);
      render(entry);
      if (entry.link.hidden) filter(entry.link.dataset.kind);
    }
  }

  tasks.onchange = () => choose(byTask.get(tasks.value)[0]);
  pairs.onchange = () => choose(byTask.get(tasks.value)[pairs.selectedIndex]);
  function step(delta) {
    const group = byTask.get(tasks.value);
    choose(group[(pairs.selectedIndex + delta + group.length) % group.length]);
  }
  $('#prev').onclick = () => step(-1);
  $('#next').onclick = () => step(1);
  filters.forEach(b => b.onclick = () => filter(b.dataset.kind));
  comparisons.forEach(entry => entry.link.addEventListener('click', event => {
    if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
    event.preventDefault();
    choose(entry);
    tasks.focus({preventScroll:true});
    $('#compare').scrollIntoView({block:'start'});
  }));
  addEventListener('popstate', read);
  read();
  $('#taskName').hidden = true;
  [tasks, $('.pairnav'), $('.filters')].forEach(el => { el.hidden = false; });
})();
