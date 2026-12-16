(() => {
  "use strict";
  const page = document.querySelector(".assembly");
  if (!page) return;
  const zh = document.documentElement.lang.startsWith("zh");
  const t = (en, cn) => zh ? cn : en;
  const find = s => page.querySelector(s);
  const all = s => Array.from(page.querySelectorAll(s));
  const pairs = JSON.parse(find("#ap-index").textContent);
  const control = find("#ap-play");
  const language = document.querySelector("header nav a[lang]");
  const original = language.href;
  const share = find(".shareclip");
  const canonical = document.querySelector('link[rel="canonical"]').href;
  const tiles = all(".ap-tile");
  let current = "grip", generation = 0, stations = [];
  const picker = find("#ap-custom");
  const trigger = find("#ap-pick");
  const runs = all(".ap-run");
  const cameras = all(".ap-camera");
  const lookup = new Map();
  for (const group of all(".ap-series")) {
    const model = group.querySelector("h3").textContent;
    const sections = runs.map(select => {
      const opt = document.createElement("optgroup");
      opt.label = model + " · " + group.dataset.level;
      select.append(opt);
      return opt;
    });
    for (const row of group.querySelectorAll("li[data-slot]")) {
      if (row.dataset.state === "missing") continue;
      const key = row.dataset.slot;
      const title = model + " · " + group.dataset.level;
      const label = row.querySelector("b").textContent + " · " + row.querySelector("small").textContent;
      const source = row.querySelector(".ap-row").href;
      const files = {};
      for (const a of row.querySelectorAll("[data-camera]")) {
        files[a.dataset.camera] = {src:a.href, mb:parseFloat(a.title)};
      }
      lookup.set(key, {title, label, source, files});
      for (const parent of sections) {
        const item = document.createElement("option");
        item.value = key;
        item.textContent = title + " · " + label;
        parent.append(item);
      }
    }
  }
  const togglePicker = open => {
    picker.hidden = !open;
    trigger.setAttribute("aria-expanded", String(open));
  };
  function pairFor(key) {
    if (Object.prototype.hasOwnProperty.call(pairs, key)) return pairs[key];
    if (!key || key.length > 72) return null;
    const keys = key.split(".");
    if (keys.length !== 2) return null;
    const views = [];
    for (const item of keys) {
      const match = /^([wt])-([a-z0-9_]+-[1-5])$/.exec(item);
      if (!match || !lookup.has(match[2])) return null;
      const [, camera, slot] = match;
      const run = lookup.get(slot);
      const name = camera === "w" ? t("Wrist", "腕部") : t("Overhead", "俯拍");
      views.push({...run.files[camera], start:0, speed:1, slot, camera,
        title:run.title, source:run.source, label:run.label + " · " + name});
    }
    const same = views[0].slot === views[1].slot;
    const note = same ?
      t("One trial in two players. Camera starts and loading times can differ.",
        "同一次试验的两路画面。相机开录和网络加载时间可能不同。") :
      t("Two raw runs including setup. The starting times are unaligned. The table records the task time.",
        "两次试验的原片都含准备过程，起点没有对齐。任务用时以原表为准。");
    return {name:t("Original", "原片"), rate:1, raw:true, views, note};
  }
  trigger.addEventListener("click", () => togglePicker(picker.hidden));
  const selection = () => runs.map((el,i) => cameras[i].value + "-" + el.value).join(".");
  for (const el of [...runs,...cameras]) {
    el.addEventListener("change", () => choose(selection(), true, true));
  }
  find("#ap-angles").addEventListener("click", () => {
    const slot = runs[0].value;
    choose("w-" + slot + ".t-" + slot, true, true);
  });

  const label = () => {
    const moving = stations.some(v => !v.paused && !v.ended);
    control.textContent = moving ? t("Pause both", "一起暂停") : t("Play both", "两边同看");
  };

  function choose(key, play, update) {
    const pair = pairFor(key);
    if (!pair) return;
    togglePicker(!!pair.raw);
    pair.views.forEach((v, i) => {
      runs[i].value = v.slot || v.key + "-" + v.trial;
      cameras[i].value = v.camera || "w";
    });
    const token = ++generation;
    current = key;
    const suffix = "?watch=" + encodeURIComponent(key);
    share.href = canonical + suffix;
    language.href = original + suffix;
    if (update && location.protocol !== "file:") history.replaceState(null, "", location.pathname + suffix);
    all("[data-pair]").forEach(b => b.setAttribute("aria-pressed", String(key === b.dataset.pair)));
    find("#ap-rate").textContent = pair.rate + "×";
    find("#ap-note").textContent = pair.note;
    find("#ap-rate").hidden = !play;
    stations = [];
    tiles.forEach((tile, i) => {
      const q = s => tile.querySelector(s);
      const view = pair.views[i];
      const old = q("video");
      old.pause();
      const media = old.cloneNode(false);
      media.removeAttribute("src");
      media.muted = true;
      media.hidden = !play;
      media.setAttribute("aria-label", [view.title, view.label, pair.name].join(" · "));
      old.replaceWith(media);
      old.removeAttribute("src");
      old.load();
      q(".ap-name strong").textContent = view.title;
      q(".ap-record").href = view.source;
      q(".ap-marker").textContent = view.label;
      const direct = view.src + (view.start ? "#t=" + view.start : "");
      q(".ap-direct").href = direct;
      q(".ap-direct").textContent = t("Original", "原片") + " · " + view.mb + " MB ↗";
      const cover = q(".ap-placeholder");
      cover.hidden = play;
      cover.querySelector("a").href = direct;
      cover.querySelector("span").textContent = pair.name;
      cover.querySelector("b").textContent = "▶ " + pair.rate + "×";
      const status = q(".ap-status");
      status.textContent = "";
      if (!play) return;
      stations.push(media);
      status.textContent = t("Loading…", "加载中…");
      const failed = t("Try the original link", "可打开原片");
      const active = () => token === generation;
      const updateStatus = message => { if (active()) status.textContent = message; };
      media.addEventListener("loadedmetadata", () => {
        if (!active()) return;
        // One continuous file is encoded at twice the task rate. Episode
        // offsets are already in file seconds. Do not scale them again.
        media.playbackRate = pair.rate / view.speed;
        if (view.start) media.currentTime = view.start;
      }, {once: true});
      media.addEventListener("error", () => { updateStatus(failed); label(); });
      media.addEventListener("playing", () => { updateStatus(""); label(); });
      media.addEventListener("waiting", () => { if (!media.paused) updateStatus(t("Loading…","加载中…")); });
      media.addEventListener("pause", () => {
        if (!media.error) updateStatus("");
        label();
      });
      media.addEventListener("ended", label);
      media.src = view.src;
      media.play().catch(() => updateStatus(media.error ? failed : t("Press play", "点播放")));
      // Leave the other side playable even if this host or one route is slow.
      setTimeout(() => {
        if (active() && media.readyState < 2 && !media.error) updateStatus(failed);
      }, 12000);
    });
    label();
  }

  control.addEventListener("click", () => {
    if (!stations.length || stations.every(v => v.ended || v.error)) return choose(current, true, true);
    if (stations.some(v => !v.paused && !v.ended)) stations.forEach(v => v.pause());
    else stations.filter(v => !v.error && !v.ended).forEach(v => v.play().catch(() => v.focus()));
    label();
  });
  all("[data-pair]").forEach(b => b.addEventListener("click", () => choose(b.dataset.pair, true, true)));
  all("[data-show]").forEach(b => b.addEventListener("click", () => {
    const filter = b.dataset.show;
    all("[data-show]").forEach(o => o.setAttribute("aria-pressed", String(b === o)));
    all(".ap-series").forEach(g => {
      for (const row of g.querySelectorAll("li")) {
        const state = row.dataset.state;
        row.hidden = !(filter === "all" || state === filter || (state === "missing" && filter === "fail"));
      }
      g.hidden = !g.querySelector("li:not([hidden])");
    });
  }));
  for (const cover of all(".ap-placeholder")) {
    const start = document.createElement("button");
    start.type = "button";
    start.className = "ap-start";
    start.setAttribute("aria-label", t("Play both recordings", "同时播放两段录像"));
    start.append(cover.querySelector("span"), cover.querySelector("b"));
    start.addEventListener("click", () => choose(current, true, true));
    cover.prepend(start);
  }
  for (const section of all(".ap-toolbar,.ap-steps,.ap-filters")) section.hidden = false;
  const link = new URLSearchParams(location.search).get("watch");
  const allowed = Boolean(pairFor(link));
  const reduced = matchMedia("(prefers-reduced-motion: reduce)");
  if (allowed) page.classList.add("ap-streaming");
  choose(allowed ? link : "grip", allowed && !reduced.matches && !navigator.connection?.saveData, false);
  reduced.addEventListener("change", e => { if (e.matches) stations.forEach(v => v.pause()); });
  document.addEventListener("visibilitychange", () => { if (document.hidden) stations.forEach(v => v.pause()); });
})();
