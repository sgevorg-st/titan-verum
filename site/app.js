(function () {
  let D = window.SITE_DATA;
  let docs = {}, repoByName = {};
  const LIVE = location.protocol.startsWith("http");
  const $ = id => document.getElementById(id);
  const esc = s => String(s).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
  const label = d => d.path.split("/").pop();
  const cvar = r => `var(--c-${r.cluster})`;
  const fileUrl = d => (LIVE ? "/file/" : "../") + d.path.split("/").map(encodeURIComponent).join("/");

  function index() {
    docs = Object.fromEntries(D.docs.map(d => [d.id, d]));
    repoByName = Object.fromEntries(D.repos.map(r => [r.name, r]));
  }

  // ---------- briefs: one page, newest first ----------
  const isBrief = d => /^desk\/briefs\/[^/]+\.md$/.test(d.path);
  function briefMeta(d) {
    const f = d.path.split("/").pop().replace(/\.md$/, "");
    let m, date, kind, part = "", t = 0;
    if ((m = f.match(/^(\d{4}-\d\d-\d\d)$/))) { date = m[1]; kind = "Morning check"; t = 917; }
    else if ((m = f.match(/^slack-pulse-(\d{4}-\d\d-\d\d)-(\d\d)(\d\d)$/))) { date = m[1]; kind = "Slack pulse"; part = m[2] + ":" + m[3]; t = +(m[2] + m[3]); }
    else if ((m = f.match(/^github-(\d{4}-\d\d-\d\d)-(\d\d)(\d\d)$/))) { date = m[1]; kind = "GitHub"; part = m[2] + ":" + m[3]; t = +(m[2] + m[3]); }
    else if ((m = f.match(/^(slack|email)-(\d{4}-\d\d-\d\d)-(am|pm)$/))) { date = m[2]; kind = m[1] === "slack" ? "Slack" : "Email"; part = m[3]; t = (m[3] === "pm" ? 1800 : 800) + (m[1] === "slack" ? 30 : 50); }
    else { date = (f.match(/\d{4}-\d\d-\d\d/) || [""])[0]; kind = f.replace(/[-_]/g, " "); }
    const day = date ? new Date(date + "T00:00:00").toLocaleDateString(undefined, { weekday: "short", month: "short", day: "numeric" }) : "";
    const gist = ((d.md || "").split(/\r?\n/).find(l => /^\s*[-*] /.test(l)) || "").replace(/^\s*[-*]\s+/, "").replace(/\[([^\]]*)\]\([^)]*\)/g, "$1").replace(/[`*_]/g, "");
    return { date, t, title: `${day} · ${kind}${part ? " · " + part : ""}`, gist: gist.length > 110 ? gist.slice(0, 108) + "…" : gist, kind };
  }
  const briefList = () => D.docs.filter(isBrief).map(d => ({ d, m: briefMeta(d) })).sort((x, y) => y.m.date.localeCompare(x.m.date) || y.d.mtime - x.d.mtime);   // newest day first, then the latest-written brief first
  const briefOpen = new Set(JSON.parse(sessionStorage.getItem("briefOpen") || "[]"));
  let briefDay = null;
  function briefsPage() {
    const all = briefList();
    const days = [...new Set(all.map(x => x.m.date))].sort().reverse();           // newest first
    if (!briefDay || !days.includes(briefDay)) briefDay = days[0] || null;
    const xs = all.filter(x => x.m.date === briefDay), i = days.indexOf(briefDay);
    const items = xs.map(({ d, m }) => `<details class="brief" data-id="${esc(d.id)}" ${briefOpen.has(d.id) ? "open" : ""}><summary><span class="bh" title="Written ${esc(new Date(d.mtime * 1000).toLocaleString())}">${esc(new Date(d.mtime * 1000).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit", hour12: false }))}</span><span class="bt">${esc(m.title.replace(/^[^·]*· /, ""))}</span><span class="bg">${esc(m.gist)}</span></summary><div class="bb">${body(d)}</div></details>`).join("");
    const nav = days.length ? `<div class="daynav"><button data-bd="older" ${i >= days.length - 1 ? "disabled" : ""} title="Previous day with briefs (←)">‹</button><span class="dlab">${esc(dayLabel(briefDay))} <i>${briefDay}</i></span><button data-bd="newer" ${i <= 0 ? "disabled" : ""} title="Next day with briefs (→)">›</button>${i > 0 ? '<button class="tod" data-bd="latest" title="Jump to the newest day (t)">Latest</button>' : ""}<span class="dcount">${xs.length} brief${xs.length === 1 ? "" : "s"}</span></div>
      <div class="bdays">${days.map(k => `<button data-bd="${k}" class="${k === briefDay ? "on" : ""}">${esc(new Date(k + "T00:00:00").toLocaleDateString(undefined, { month: "short", day: "numeric" }))} <i>${all.filter(x => x.m.date === k).length}</i></button>`).join("")}</div>` : "";
    return `<h1>Briefs</h1><div class="path">${all.length} briefs across ${days.length} day${days.length === 1 ? "" : "s"} · one day at a time · written by the scheduled jobs into desk/briefs/</div>${nav}${items || '<p class="none">No briefs yet.</p>'}`;
  }
  function briefStep(to) {
    const days = [...new Set(briefList().map(x => x.m.date))].sort().reverse(), i = days.indexOf(briefDay);
    briefDay = to === "older" ? days[Math.min(i + 1, days.length - 1)] : to === "newer" ? days[Math.max(i - 1, 0)] : to === "latest" ? days[0] : to;
    $("doc").innerHTML = briefsPage(); wireBriefs(); window.scrollTo(0, 0);
  }
  function wireBriefs() {
    $("doc").querySelectorAll("[data-bd]").forEach(b => (b.onclick = () => briefStep(b.dataset.bd)));
    $("doc").querySelectorAll("details.brief").forEach(el => (el.ontoggle = () => {
      el.open ? briefOpen.add(el.dataset.id) : briefOpen.delete(el.dataset.id);
      sessionStorage.setItem("briefOpen", JSON.stringify([...briefOpen]));
    }));
  }

  // ---------- sidebar tree (mirrors folders) ----------
  // Folders start open, except desk/execution: past days start closed (today open), and days of a finished
  // ISO week fold under one closed "Week NN" folder. Display only: files and #/ links are unchanged.
  // Only toggles that differ from the default are remembered (per tab), so a live refresh or reload keeps them.
  const EXEC = "desk/execution/";
  const isoWeek = s => {   // [ISO year, ISO week] of a YYYY-MM-DD day
    const d = new Date(s + "T00:00:00Z"); d.setUTCDate(d.getUTCDate() + 3 - (d.getUTCDay() + 6) % 7);   // that week's Thursday
    return [d.getUTCFullYear(), Math.ceil(((d - Date.UTC(d.getUTCFullYear(), 0, 1)) / 864e5 + 1) / 7)];
  };
  const weekKey = s => { const [y, w] = isoWeek(s); return `${y}-W${String(w).padStart(2, "0")}`; };
  const treeDefault = k => {
    if (k.startsWith("page:")) return false;   // a task's sub-pages start folded
    const m = k.startsWith(EXEC) && k.slice(EXEC.length).match(/^(\d{4}-\d\d-\d\d)$|^week-/);
    return m ? m[1] === calcToday() : true;
  };
  let treeOv = {};
  try { treeOv = JSON.parse(sessionStorage.getItem("treeOpen") || "{}"); } catch (e) {}
  // top-level sections (working surface, Fleet, Brain) fold too; that choice is kept across reloads (localStorage.sideSec)
  const SEC_DEFAULT = { desk: true, fleet: true, brain: false };
  let secOv = {};
  try { secOv = JSON.parse(localStorage.getItem("sideSec") || "{}"); } catch (e) {}
  const secIsOpen = k => (k in secOv ? secOv[k] : SEC_DEFAULT[k]);
  $("tree").addEventListener("toggle", e => {
    const el = e.target, s = el.dataset && el.dataset.sec;
    if (el.tagName !== "DETAILS" || !s) return;
    if (el.open === SEC_DEFAULT[s]) delete secOv[s]; else secOv[s] = el.open;
    try { localStorage.setItem("sideSec", JSON.stringify(secOv)); } catch (e2) {}
  }, true);
  $("tree").addEventListener("toggle", e => {
    const el = e.target, k = el.dataset && el.dataset.k;
    if (el.tagName !== "DETAILS" || !k) return;
    if (el.dataset.auto) { delete el.dataset.auto; return; }   // opened to show the current page, not by the owner
    if (el.open === treeDefault(k)) delete treeOv[k]; else treeOv[k] = el.open;
    try { sessionStorage.setItem("treeOpen", JSON.stringify(treeOv)); } catch (e2) {}
  }, true);
  const isOpen = k => (k in treeOv ? treeOv[k] : treeDefault(k));
  // desk/execution: group days of finished weeks under "week-<yyyy>-Wnn" pseudo-folders (sorted before the loose days)
  function foldWeeks(n) {
    const cur = weekKey(calcToday()), out = { kids: {}, docs: n.docs };
    Object.keys(n.kids).forEach(k => {
      const wk = /^\d{4}-\d\d-\d\d$/.test(k) && weekKey(k);
      if (!wk || wk >= cur) { out.kids[k] = n.kids[k]; return; }
      const g = out.kids["week-" + wk] ||= { kids: {}, docs: [], week: wk };
      g.kids[k] = n.kids[k];
    });
    return out;
  }
  const weekHead = n => {
    const days = Object.keys(n.kids).sort(), fmt = s => new Date(s + "T00:00:00").toLocaleDateString(undefined, { month: "short", day: "numeric" });
    const range = fmt(days[0]) + (days.length > 1 ? "–" + fmt(days[days.length - 1]) : "");
    return `<span title="ISO week ${esc(n.week)} · ${days.length} day${days.length === 1 ? "" : "s"}">Week ${esc(n.week.slice(-2))} <i>${esc(range)}</i></span>`;
  };
  // execution pages follow the do tree: a sub-do's page folds under its parent do's page, at any depth.
  // A child page started on a later day is listed in its own day too, and under its parent with its date.
  const dayOf = id => id.slice(EXEC.length).split("/")[0];
  function pageUp() {   // child page id → parent page id, from the do tree
    const byId = {}, up = {};
    (D.todos || []).forEach(t => (byId[t.id] = t));
    const ex = t => ((t && t.docs) || []).filter(i => i.startsWith(EXEC) && docs[i]);
    (D.todos || []).forEach(t => {
      let p = byId[t.parent];
      while (p && !ex(p).length) p = byId[p.parent];   // skip parent dos that have no page
      const pp = p && ex(p)[0];
      if (pp) ex(t).forEach(c => { if (c !== pp && !up[c]) up[c] = pp; });
    });
    return up;
  }
  // execution pages sort by when their task was created (the earliest do that links the page); pages no do links go last, by name
  function createdOf() {
    const c = {};
    (D.todos || []).forEach(t => ((t.docs || []).concat(t.refs || [])).forEach(i => {
      if (i.startsWith(EXEC) && t.created && (!c[i] || t.created < c[i])) c[i] = t.created;
    }));
    return c;
  }
  const byCreated = c => (a, b) => (c[a.id] || "~").localeCompare(c[b.id] || "~") || label(a).localeCompare(label(b));
  function pageNode(d, up, day, seen = new Set(), cr = createdOf()) {
    const link = `<a href="#/${d.id}" data-id="${d.id}" title="${esc(d.path)}">${esc(label(d))}${dayOf(d.id) !== day ? ` <i class="pday">${esc(dayOf(d.id).slice(5))}</i>` : ""}</a>`;
    seen.add(d.id);
    const kids = Object.keys(up).filter(c => up[c] === d.id && !seen.has(c)).map(c => docs[c]).sort(byCreated(cr));
    if (!kids.length) return link;
    const key = "page:" + d.id, cur = currentId();
    const open = key in treeOv ? treeOv[key] : kids.some(k => k.id === cur);
    return `<details ${open ? "open" : ""} data-k="${esc(key)}" class="pg"><summary>${link}</summary><div class="kids">${kids.map(k => pageNode(k, up, day, seen, cr)).join("")}</div></details>`;
  }
  function buildTree() {
    const root = { kids: {}, docs: [] };
    D.docs.filter(d => !isBrief(d)).forEach(d => {
      const parts = d.path.split("/");
      let n = root;
      parts.slice(0, -1).forEach(p => (n = n.kids[p] ||= { kids: {}, docs: [] }));
      n.docs.push(d);
    });
    const render = (n, prefix) => {
      let h = "";
      if (prefix === EXEC && !n.week) n = foldWeeks(n);
      // a week folder is display-only: its days keep their real keys (desk/execution/<day>)
      const keyOf = k => (n.kids[k].week ? EXEC : prefix) + k;
      const kidPrefix = k => (n.kids[k].week ? EXEC : prefix + k + "/");
      Object.keys(n.kids).sort((a, b) => (!!n.kids[b].week - !!n.kids[a].week) || a.localeCompare(b)).forEach(k => {
        const key = keyOf(k);
        const idx = n.kids[k].docs.find(d => /\/index\.md$/i.test(d.path));   // a folder's index.md is the folder's own page
        const head = n.kids[k].week ? weekHead(n.kids[k]) : idx ? `<a class="fidx" href="#/${idx.id}" data-id="${idx.id}" title="${esc(idx.path)}">${esc(k)}/</a>` : `${esc(k)}/`;
        h += `<details ${isOpen(key) ? "open" : ""} data-k="${esc(key)}"${n.kids[k].week ? ' class="wk"' : ""}><summary>${head}</summary><div class="kids">${render(n.kids[k], kidPrefix(k))}</div></details>`;
      });
      const cr = prefix.startsWith(EXEC) ? createdOf() : {};
      n.docs.sort(prefix.startsWith(EXEC) ? byCreated(cr) : (a, b) => label(a).localeCompare(label(b)));
      const here = new Set(n.docs.map(d => d.id)), up = prefix.startsWith(EXEC) ? pageUp() : {};
      // a sub-do's page sits under its parent do's page, not loose in the day (unless its parent is in another day)
      n.docs.filter(d => !/\/index\.md$/i.test(d.path) && !here.has(up[d.id])).forEach(d => (h += pageNode(d, up, dayOf(d.id), new Set(), cr)));
      return h;
    };
    const nOpen = (D.todos || []).filter(t => !t.done && !t.parent).length;
    const sec = (k, name, body) => `<details class="side" data-sec="${k}" ${secIsOpen(k) ? "open" : ""}><summary class="tsec">${name}</summary>${body}</details>`;
    const tools = `<a class="tool todo" href="#/todos" data-id="todos">do <b id="tcount" class="dot" title="open dos">${nOpen ? "●" : ""}</b></a><a class="tool brf" href="#/briefs" data-id="briefs">briefs <b class="plain" title="briefs today">${briefList().filter(x => x.m.date === calcToday()).length || ""}</b></a><a class="tool auto" href="#/automations" data-id="automations">automations</a>`;
    $("tree").innerHTML = sec("desk", `${D.me && D.me.first ? esc(D.me.first) + "'s" : "My"} working surface`, tools + (root.kids.desk ? render(root.kids.desk, "desk/") : ""))
      + (root.kids.fleet ? sec("fleet", "Fleet", render(root.kids.fleet, "fleet/")) : "")   // no fleet/ folder: no Fleet section
      + sec("brain", "Brain", root.kids.brain ? render(root.kids.brain, "brain/") : "");
    markActive();
  }
  function markActive() {
    const id = currentId();
    document.querySelectorAll("#tree a").forEach(a => a.classList.toggle("on", a.dataset.id === id));
    // show the open page: unfold the task folders around it (not remembered as the owner's choice)
    document.querySelectorAll("#tree a.on").forEach(a => {
      for (let p = a.parentElement.closest("details.pg"); p; p = p.parentElement.closest("details.pg"))
        if (!p.open && !(a.parentElement.tagName === "SUMMARY" && a.parentElement.parentElement === p)) { p.dataset.auto = "1"; p.open = true; }
    });
  }

  // ---------- connections panel ----------
  const chips = ids => ids.length ? ids.map(i => `<a class="chip" href="#/${i}">${esc(docs[i].title)}</a>`).join("") : `<span class="none">none</span>`;
  function connections(d) {
    // one quiet line; empty groups are left out
    const short = t => t.split(/:| — /)[0].trim();
    const keep = i => docs[i] && !i.startsWith("desk/briefs/");   // briefs are noise here
    const lk = ids => ids.map(i => `<a href="#/${i}" title="${esc(docs[i].title)}">${esc(short(docs[i].title))}</a>`).join(", ");
    const out = d.links.filter(keep), back = d.backlinks.filter(i => keep(i) && !d.links.includes(i));
    const rel = d.related.filter(i => keep(i) && !out.includes(i) && !back.includes(i)).slice(0, 4);
    const parts = [];
    if (out.length) parts.push(`<span class="k">→</span> ${lk(out)}`);
    if (back.length) parts.push(`<span class="k">←</span> ${lk(back)}`);
    if (rel.length) parts.push(`<span class="k">related</span> ${lk(rel)}`);
    const repos = d.repos.filter(n => repoByName[n]);
    if (repos.length) parts.push(`<span class="k">repos</span> ${repos.map(n => `<span title="${esc(repoByName[n].role)}">${esc(n)}</span>`).join(", ")}`);
    if (d.tickets.length) parts.push(`<span class="k">tickets</span> ${d.tickets.join(", ")}`);
    const open = (D.todos || []).filter(t => !t.done && !t.parent && (d.todos || []).includes(t.id));
    if (open.length) parts.push(`<span class="k">do</span> <a href="#/todos">${open.length} open</a>`);
    if (!parts.length) return "";
    const n = out.length + back.length + rel.length;
    return `<details class="connfold"><summary>Links${n ? ` (${n})` : ""}</summary>${parts.join(`<span class="sep">·</span>`)}</details>`;   // folded: the list is long and rarely needed
  }
  function docTodos(d) {
    const open = (D.todos || []).filter(t => !t.done && !t.parent && (d.todos || []).includes(t.id));
    return open.length ? open.slice(0, 8).map(t => `<a class="chip" href="#/todos" title="${esc(t.text)}">☐ ${esc(t.text.slice(0, 48))}${t.text.length > 48 ? "…" : ""}</a>`).join("") + (open.length > 8 ? `<span class="none">+${open.length - 8} more</span>` : "") : `<span class="none">none open</span>`;
  }

  function csvTable(t) {
    const rows = t.trim().split(/\r?\n/).slice(0, 500).map(l => (l.match(/("([^"]|"")*"|[^,]*)(,|$)/g) || []).map(c => c.replace(/,$/, "").replace(/^"|"$/g, "").replace(/""/g, '"')));
    return "<table>" + rows.map((r, i) => "<tr>" + r.map(c => `<${i ? "td" : "th"}>${esc(c)}</${i ? "td" : "th"}>`).join("") + "</tr>").join("") + "</table>";
  }
  function body(d) {
    const note = d.size > 1e6 ? `<p class="none">too large to preview (${Math.round(d.size / 1024)} KB)</p>` : "";
    switch (d.kind) {
      case "md": return marked.parse(d.md);
      case "text": case "code": return note || `<pre><code>${esc(d.md)}</code></pre>`;
      case "csv": return note || csvTable(d.md);
      case "image": return `<img class="media" src="${fileUrl(d)}" alt="${esc(d.title)}">`;
      case "pdf": return `<iframe class="frame" src="${fileUrl(d)}"></iframe>`;
      case "html": return `<iframe class="frame" sandbox src="${fileUrl(d)}"></iframe>`;
      default: return `<p>No preview for this file type.</p>`;
    }
  }
  const dl = d => `<a class="dl" href="${fileUrl(d)}" ${d.kind === "file" ? "download" : 'target="_blank"'}>open raw ↗</a>`;


  // ---------- todos ----------
  const calcToday = () => { const d = new Date(); return new Date(d - d.getTimezoneOffset() * 6e4).toISOString().slice(0, 10); };
  let today = calcToday();   // refreshed on every Do render so a tab left open overnight does not keep yesterday as "today"
  const addDays = (s, n) => { const d = new Date(s + "T00:00:00"); d.setDate(d.getDate() + n); return new Date(d - d.getTimezoneOffset() * 6e4).toISOString().slice(0, 10); };
  const dayLabel = s => s === today ? "Today" : s === addDays(today, 1) ? "Tomorrow" : s === addDays(today, -1) ? "Yesterday" : new Date(s + "T00:00:00").toLocaleDateString(undefined, { weekday: "long", month: "short", day: "numeric" });
  let listFilter = "all";
  async function api(body) {
    const r = await fetch("/api/todos", { method: "POST", headers: { "X-Requested-With": "brain-site", "Content-Type": "application/json" }, body: JSON.stringify(body) });
    if (!r.ok) throw new Error(await r.text());
    return r.json();
  }
  function patchLocal(id, fields) { const t = D.todos.find(x => x.id === id); if (t) Object.assign(t, fields); }
  async function mutate(body, local) {
    if (local) local();
    renderTodos(); const c = $("tcount"); if (c) c.textContent = D.todos.some(t => !t.done && !t.parent) ? "●" : "";
    try { await api(body); } catch (e) { alert("Not saved: " + e.message); refresh(); }
  }
  function todoChips(t, skipSrc) {
    let h = "";
    (t.tickets || []).forEach(k => (h += `<span class="chip tk">${k}</span>`));
    (t.repos || []).forEach(n => { const r = repoByName[n]; if (r) h += `<span class="chip repo" style="--cc:${cvar(r)}">${esc(n)}</span>`; });
    const refs = new Set(t.refs || []);
    const ds = (t.docs || []).filter(i => docs[i]).sort((a, b) => (refs.has(b) ? 1 : 0) - (refs.has(a) ? 1 : 0));
    // an execution page (desk/execution/<day>/<item>) means work has started: show it first, as "▶ in progress"
    const ex = ds.filter(i => i.startsWith("desk/execution/"));
    ex.forEach(i => (h += `<a class="chip exec" href="#/${i}" title="${esc(docs[i].title)} · started ${i.split("/")[2]}">▶ in progress</a>`));
    ds.filter(i => !ex.includes(i)).slice(0, 3).forEach(i => (h += `<a class="chip" href="#/${i}">${esc(docs[i].title.slice(0, 34))}</a>`));
    if (ds.length > 3) h += `<span class="chip src" title="${esc(ds.slice(3).map(i => docs[i].title).join(" · "))}">+${ds.length - 3} notes</span>`;
    if (t.source && t.source.url) { if (!skipSrc) h += `<a class="chip src" href="${esc(t.source.url)}" target="_blank" rel="noopener">source ↗</a>`; }
    else if (t.source && t.source.type && t.source.type !== "manual") h += `<span class="chip src">${esc(t.source.type)}</span>`;
    return h;
  }
  const bk = t => (t.bucket === "direction" ? "direction" : "work");
  let bucketFilter = "split", viewDay = today, subOpen = null;
  let focusMode = localStorage.getItem("doFocus") !== "all";   // default: focus on today
  const nowIso = () => new Date(Date.now() - new Date().getTimezoneOffset() * 6e4).toISOString().slice(0, 19);
  const kidsOf = id => D.todos.filter(c => c.parent === id).sort((x, y) => (x.created || "").localeCompare(y.created || ""));
  const doneDay = t => (t.doneAt || t.day || "").slice(0, 10);
  // shared behaviour for any row: tick, delete, click-to-edit text
  function wireRow(r, t) {
    const cb = r.querySelector("input[type=checkbox]");
    cb.onchange = () => mutate({ op: "update", id: t.id, fields: { done: cb.checked } }, () => patchLocal(t.id, { done: cb.checked, doneAt: cb.checked ? nowIso() : null }));
    r.querySelector(".x").onclick = () => mutate({ op: "delete", id: t.id }, () => { D.todos = D.todos.filter(x => x.id !== t.id && x.parent !== t.id); });
    const tt = r.querySelector(".tt");
    tt.onclick = () => { if (tt.isContentEditable) return; tt.contentEditable = "plaintext-only"; tt.focus(); };
    tt.onkeydown = e => { if (e.key === "Enter") { e.preventDefault(); tt.blur(); } else if (e.key === "Escape") { tt.textContent = t.text; tt.blur(); } };
    tt.onblur = () => {
      if (!tt.isContentEditable) return; tt.contentEditable = "false";
      const v = tt.textContent.trim();
      if (v && v !== t.text) mutate({ op: "update", id: t.id, fields: { text: v } }, () => patchLocal(t.id, { text: v })); else tt.textContent = t.text;
    };
  }
  // a sub-todo line; with ctx=true it is shown outside its parent, prefixed "parent ›"
  function subRow(c, ctx) {
    const r = document.createElement("div");
    r.className = "titem sub" + (c.done ? " done" : "") + (c.cancelled ? " cancelled" : "");
    const par = ctx && D.todos.find(x => x.id === c.parent);
    r.innerHTML = `<input type="checkbox" ${c.done ? "checked" : ""}>${par ? `<span class="ctx" title="${esc(par.text)}">${esc(par.text.slice(0, 28))}${par.text.length > 28 ? "…" : ""} ›</span>` : ""}<span class="tt" title="${esc(c.text + (c.notes ? "\n\n" + c.notes : ""))}">${esc(c.text)}</span>${c.cancelled ? '<span class="tcan">cancelled</span>' : ""}${ctx ? "" : `<span class="tchips subchips">${todoChips(c)}</span>`}<button class="x" title="Delete">✕</button>`;
    wireRow(r, c);
    return r;
  }
  let dragId = null;
  function todoRow(t, opts) {
    opts = opts || {};
    const g = document.createElement("div"); g.className = "tgroup"; g.dataset.id = t.id;
    const r = document.createElement("div");
    r.className = "titem" + (t.done ? " done" : "") + (t.cancelled ? " cancelled" : "");
    const kids = opts.flat ? [] : kidsOf(t.id), nd = kids.filter(k => k.done).length;
    const srcBtn = t.source && t.source.url ? `<a class="srcbtn" href="${esc(t.source.url)}" target="_blank" rel="noopener" title="Open the source">source ↗</a>` : "";
    r.innerHTML = `<input type="checkbox" ${t.done ? "checked" : ""}><div class="tbody"><div class="tline">${kids.length ? `<span class="prog ${nd === kids.length ? "all" : ""}" title="sub-todos done">${nd}/${kids.length}</span>` : ""}<span class="tt" title="${esc(t.text + (t.notes ? "\n\n" + t.notes : ""))}">${esc(t.text)}</span>${t.cancelled ? '<span class="tcan">cancelled</span>' : ""}</div><div class="tchips">${srcBtn}<span class="tlist">${esc(t.list)}</span>${todoChips(t, true)}</div></div>${!t.done && !opts.flat && bk(t) === "work" && t.day !== today ? '<button class="tod" title="Move to today (no date picker needed)">today</button>' : ""}<button class="addsub" title="Add a sub-todo">+</button><button class="bk" title="Move to ${bk(t) === "work" ? "Direction" : "Work"}">${bk(t) === "work" ? "W" : "D"}</button><input type="date" class="${t.day ? "" : "nodate"}" value="${t.day || ""}" title="Target day"><button class="x" title="Delete (and its sub-todos)">✕</button>`;
    wireRow(r, t);
    r.querySelector(".bk").onclick = () => { const v = bk(t) === "work" ? "direction" : "work"; mutate({ op: "update", id: t.id, fields: { bucket: v } }, () => { patchLocal(t.id, { bucket: v }); kidsOf(t.id).forEach(k => (k.bucket = v)); }); };
    const tod = r.querySelector(".tod");
    if (tod) tod.onclick = () => mutate({ op: "update", id: t.id, fields: { day: today } }, () => patchLocal(t.id, { day: today }));
    const dt = r.querySelector("input[type=date]");
    dt.onchange = () => mutate({ op: "update", id: t.id, fields: { day: dt.value || null } }, () => patchLocal(t.id, { day: dt.value || null }));
    if (!opts.flat && !t.done && LIVE) {
      // drag the grip to move this box (with its sub-todos) up or down within its group
      const grip = document.createElement("span"); grip.className = "grip"; grip.textContent = "⋮⋮"; grip.title = "Drag to reorder; sub-todos move with it";
      r.prepend(grip);
      grip.onmousedown = () => { g.draggable = true; };
      grip.onmouseup = () => { g.draggable = false; };
      const clearMarks = () => document.querySelectorAll(".drop-before,.drop-after,.dragging").forEach(x => x.classList.remove("drop-before", "drop-after", "dragging"));
      g.ondragstart = e => { if (!g.draggable) return e.preventDefault(); dragId = t.id; e.dataTransfer.setData("text/plain", t.id); e.dataTransfer.effectAllowed = "move"; g.classList.add("dragging"); };
      g.ondragend = () => { g.draggable = false; dragId = null; clearMarks(); };
      g.ondragover = e => {
        if (!dragId || dragId === t.id) return;
        if (![...g.parentElement.children].some(c => c.dataset && c.dataset.id === dragId)) return;   // same group only
        e.preventDefault();
        const rc = g.getBoundingClientRect(), after = e.clientY > rc.top + rc.height / 2;
        g.classList.toggle("drop-after", after); g.classList.toggle("drop-before", !after);
      };
      g.ondragleave = () => g.classList.remove("drop-before", "drop-after");
      g.ondrop = e => {
        if (!dragId || dragId === t.id) return;
        e.preventDefault();
        const after = g.classList.contains("drop-after"), moving = dragId;
        const ids = [...g.parentElement.children].map(c => c.dataset && c.dataset.id).filter(i => i && i !== moving);
        ids.splice(ids.indexOf(t.id) + (after ? 1 : 0), 0, moving);
        clearMarks(); dragId = null;
        mutate({ op: "reorder", ids }, () => ids.forEach((id, i) => patchLocal(id, { rank: (i + 1) * 10 })));
      };
    }
    g.append(r);
    if (kids.length || subOpen === t.id) {
      const box = document.createElement("div"); box.className = "tsub";
      kids.forEach(k => box.append(subRow(k)));
      if (subOpen === t.id) {
        const f = document.createElement("input"); f.type = "text"; f.className = "subin"; f.placeholder = "Sub-todo… Enter adds another, Esc closes";
        f.onkeydown = e => {
          if (e.key === "Escape") { subOpen = null; renderTodos(); }
          else if (e.key === "Enter" && f.value.trim()) {
            e.preventDefault();
            const text = f.value.trim();
            D.todos.push({ id: "tmp" + Date.now(), text, parent: t.id, done: false, list: t.list, bucket: bk(t), created: nowIso(), tickets: [], repos: [], docs: [], source: { type: "manual" } });
            renderTodos();
            api({ op: "add", text, parent: t.id }).then(refresh).catch(e2 => { alert("Not saved: " + e2.message); refresh(); });
          }
        };
        box.append(f);
        setTimeout(() => f.focus(), 0);
      }
      g.append(box);
    }
    r.querySelector(".addsub").onclick = () => { subOpen = subOpen === t.id ? null : t.id; renderTodos(); };
    return g;
  }
  // collapsed by default; only parents you expanded are remembered
  const dtExpanded = new Set(JSON.parse(localStorage.getItem("dtExpanded") || "[]"));
  const toggleDt = id => { dtExpanded.has(id) ? dtExpanded.delete(id) : dtExpanded.add(id); localStorage.setItem("dtExpanded", JSON.stringify([...dtExpanded])); renderTodos(); };
  // Done-today line: just text, sub-todos indented under their parent, quiet source link at the end (no card)
  function dtRow(t, isKid, nKids) {
    const r = document.createElement("div");
    r.className = "dtl" + (isKid ? " kid" : "") + (t.done ? " done" : "") + (t.cancelled ? " cancelled" : "");
    const src = t.source && t.source.url ? `<a class="dsrc" href="${esc(t.source.url)}" target="_blank" rel="noopener">source ↗</a>` : "";
    const open = dtExpanded.has(t.id);
    r.innerHTML = `${nKids ? `<button class="car" title="${open ? "Collapse" : "Expand"}">${open ? "▾" : "▸"}</button>` : isKid ? "" : '<span class="car sp"></span>'}<input type="checkbox" ${t.done ? "checked" : ""}><span class="tt" title="${esc(t.text + (t.notes ? "\n\n" + t.notes : ""))}">${esc(t.text)}</span>${t.cancelled ? '<span class="tcan">cancelled</span>' : ""}${nKids ? `<span class="dn">${nKids}</span>` : ""}${src}<button class="x" title="Delete">✕</button>`;
    wireRow(r, t);
    if (nKids) r.querySelector(".car").onclick = () => toggleDt(t.id);
    return r;
  }
  function dayNav(dayDone) {
    const isT = viewDay === today;
    return `<div class="daynav"><button data-d="-1" title="Previous day (←)">‹</button><span class="dlab">${esc(dayLabel(viewDay))} <i>${viewDay}</i></span><button data-d="1" title="Next day (→)">›</button>${isT ? "" : '<button class="tod" data-d="0" title="Back to today (t)">Today</button>'}<span class="dcount">✓ ${dayDone} done</span></div>`;
  }
  function renderTodos() {
    today = calcToday();
    const all = D.todos || [];
    const root = $("doc");
    const lists = [...new Set(all.map(t => t.list))].sort();
    const mine = t => listFilter === "all" || t.list === listFilter;
    const isToday = t => t.done && (t.doneAt || "").slice(0, 10) === today;
    const doneTodayAll = all.filter(t => mine(t) && isToday(t));
    const header = n => `<h1>Do <span class="dchip" title="Ticked today">✓ ${doneTodayAll.length} today</span></h1><div class="path">${n} open · ${all.length} items · desk/todos/todos.json · live</div>`;
    const nOpen = all.filter(t => !t.done && !t.parent).length;
    const wireNav = () => {
      root.querySelectorAll(".daynav button").forEach(b => (b.onclick = () => { const n = +b.dataset.d; viewDay = n === 0 ? today : addDays(viewDay, n); renderTodos(); }));
      root.querySelectorAll(".buckets button[data-b]").forEach(b => (b.onclick = () => { bucketFilter = b.dataset.b; renderTodos(); }));
      root.querySelectorAll(".buckets button[data-f]").forEach(b => (b.onclick = () => { focusMode = b.dataset.f === "focus"; localStorage.setItem("doFocus", focusMode ? "focus" : "all"); renderTodos(); }));
    };
    // ---- day view: any day other than today ----
    if (viewDay !== today) {
      const fut = viewDay > today;
      const items = fut ? all.filter(t => !t.done && !t.parent && t.day === viewDay)
                        : all.filter(t => t.done && doneDay(t) === viewDay);
      const est = !fut && items.some(t => !t.doneAt);
      let html = header(nOpen) + dayNav(fut ? 0 : items.length).replace(/<span class="dcount">.*?<\/span>/, fut ? `<span class="dcount">${items.length} planned</span>` : `<span class="dcount">✓ ${items.length} done</span>`);
      const block = (b, title) => {
        const xs = items.filter(t => bk(t) === b);
        return xs.length ? `<section class="tsec"><h2><span>${title}</span><span>${xs.length}</span></h2><div class="tbox" data-p="${b}"></div></section>` : "";
      };
      html += `<div class="tcols work">${block("work", "Work") + block("direction", "Direction") || `<p class="none">${fut ? "Nothing planned for this day." : "Nothing was ticked this day."}</p>`}</div>`;
      if (est) html += `<p class="none">~ items imported before completion times were tracked are placed by their target day.</p>`;
      root.innerHTML = html;
      ["work", "direction"].forEach(b => { const box = root.querySelector(`.tbox[data-p="${b}"]`); if (box) items.filter(t => bk(t) === b).sort((x, y) => (y.doneAt || "").localeCompare(x.doneAt || "")).forEach(x => box.append(x.parent ? subRow(x, true) : todoRow(x))); });
      wireNav();
      return;
    }
    const done = all.filter(t => mine(t) && t.done && !t.parent && !isToday(t));
    const openOf = b => all.filter(t => mine(t) && !t.done && !t.parent && bk(t) === b);
    const cnt = b => all.filter(t => !t.done && !t.parent && bk(t) === b).length;
    const tabs = [["split", "Split"], ["work", "Work"], ["direction", "Direction"]];
    // Work: grouped by target day. Direction: flat reading/ideas queue, no due dates, never "overdue".
    // Same structure for both columns. Work flags past dates as Overdue; Direction never nags: undated and past items sit in "Queue".
    const groupsFor = (b, items) => {
      // started items (linked execution page) float into their own group at the top, whatever their day
      const isProg = t => (t.docs || []).some(i => i.startsWith("desk/execution/"));
      const prog = items.filter(isProg); items = items.filter(t => !isProg(t));
      const g = {}; items.forEach(t => (g[t.day || "none"] ||= []).push(t));
      const days = Object.keys(g).filter(k => k !== "none").sort();
      const past = days.filter(k => k < today).flatMap(k => g[k]);
      const upcoming = days.filter(k => k >= today).map(k => [dayLabel(k) + (dayLabel(k).includes(",") ? "" : " · " + k), k === today ? "today" : "", g[k]]);
      const rest = g.none || [];
      const parts = b === "work" ? [["Overdue", "od", past], ...upcoming, ["No target day", "", rest]]
                                 : [...upcoming, ["Queue", "", [...past, ...rest].sort((x, y) => (y.created || "").localeCompare(x.created || ""))]];   // newest first
      const rk = t => (t.rank == null ? 1e9 : t.rank);   // manual order first (rank set by drag and drop), the rest keep their usual order
      parts.unshift(["In progress", "prog", prog]);
      parts.forEach(p => { p[2] = p[2].map((x, i) => [x, i]).sort((u, v) => (rk(u[0]) - rk(v[0])) || (u[1] - v[1])).map(q => q[0]); });
      return parts.filter(p => p[2].length);
    };
    // focus: Work shows only Overdue + today; "everything" shows all days. Direction is undated, so it never changes.
    const focusCut = gs => focusMode ? gs.filter(p => p[1] === "prog" || p[1] === "od" || p[1] === "today") : gs;
    const G = { work: focusCut(groupsFor("work", openOf("work"))), direction: groupsFor("direction", openOf("direction")) };
    const hiddenW = openOf("work").length - G.work.reduce((n, p) => n + p[2].length, 0);
    const empty = { work: "Nothing open. Add the next thing you're working on.", direction: "Nothing queued. Industry reading and ideas go here." };
    const col = (b, title, items) => `<div class="tcol ${b}" data-b="${b}"><div class="tcolh"><span>${title}</span><span>${items.length} open</span></div>${G[b].map(([t, c, xs]) => `<section class="tsec"><h2 class="${c}"><span>${esc(t)}</span><span>${c === "od" && LIVE ? '<button class="mvall" title="Move every overdue item to today">move all to today</button> ' : ""}${xs.length}</span></h2><div class="tbox" data-p="${b}:${esc(t)}"></div></section>`).join("") || `<p class="none">${empty[b]}</p>`}</div>`;
    const showW = bucketFilter !== "direction", showD = bucketFilter !== "work";
    // done today: top-level items, plus sub-todos whose parent was not itself finished today
    const dtItems = doneTodayAll.filter(t => !t.parent || !isToday(D.todos.find(x => x.id === t.parent) || {}));
    const dayDoneCount = all.filter(t => t.done && doneDay(t) === today).length;
    let html = header(nOpen) + dayNav(dayDoneCount);
    html += `<div class="buckets">${tabs.map(([k, n]) => `<button class="${k === bucketFilter ? "on" : ""}" data-b="${k}">${n}${k === "split" ? "" : " <i>" + cnt(k) + "</i>"}</button>`).join("")}<span class="fsep"></span><button class="${focusMode ? "on" : ""}" data-f="focus" title="Work: only overdue and today">Today</button><button class="${focusMode ? "" : "on"}" data-f="all" title="Work: every day">Everything${hiddenW && focusMode ? " <i>+" + hiddenW + "</i>" : ""}</button></div>`;
    if (!LIVE) html += `<p class="none">Static snapshot: open via the live server to edit.</p>`;
    html += `<div class="filters">${["all", ...lists].map(l => `<button class="${l === listFilter ? "on" : ""}" data-l="${esc(l)}">${esc(l)}${l === "all" ? "" : " <i>" + all.filter(t => t.list === l && !t.done && !t.parent).length + "</i>"}</button>`).join("")}</div>`;
    html += `<form id="tf"><input type="text" id="ttxt" placeholder="Short title… (mention SKY-123, a repo or a note and it links automatically)" maxlength="80" required><input type="date" id="tday" value="${today}"><select id="tbk"><option value="work"${bucketFilter === "direction" ? "" : " selected"}>Work</option><option value="direction"${bucketFilter === "direction" ? " selected" : ""}>Direction</option></select><input type="text" id="tlist" list="tlists" placeholder="list" value="${listFilter === "all" ? "inbox" : esc(listFilter)}" size="9"><datalist id="tlists">${lists.map(l => `<option value="${esc(l)}">`).join("")}</datalist><button class="p">Add</button></form>`;
    const sg = D.suggestions || [];
    if (sg.length) html += `<div class="sugg"><div class="sgh">Suggested · ${sg.length} <i>nothing is added until you approve</i></div>${sg.map(s => `<div class="sgi" data-id="${esc(s.id)}"><button class="ok" title="Add to ${s.bucket === "direction" ? "Direction" : "Work"}">✓</button><span class="sgt" title="${esc(s.text + (s.why ? "\n\n" + s.why : ""))}">${esc(s.text)}</span><span class="sgw">${esc(s.why || "")}</span>${s.source && s.source.url ? `<a class="srcbtn" href="${esc(s.source.url)}" target="_blank" rel="noopener">source ↗</a>` : ""}<span class="sgb">${s.bucket === "direction" ? "D" : "W"}</span><button class="no" title="Dismiss">✕</button></div>`).join("")}</div>`;
    html += `<div class="tcols ${bucketFilter}">${showW ? col("work", "Work", openOf("work")) : ""}${showD ? col("direction", "Direction", openOf("direction")) : ""}</div>`;
    html += `<div class="dtoday"><span class="dth">✓ Done today · ${doneTodayAll.length}</span>${dtItems.length ? '<div class="tbox" data-p="__dt"></div>' : '<span class="none"> Nothing ticked yet. The first one counts.</span>'}</div>`;
    root.innerHTML = html;
    ["work", "direction"].forEach(b => G[b].forEach(([t, , xs]) => { const box = root.querySelector(`.tbox[data-p="${b}:${CSS.escape(t)}"]`); if (box) xs.forEach(x => box.append(todoRow(x))); }));
    const mv = root.querySelector(".mvall");
    if (mv) mv.onclick = () => {
      const od = (G.work.find(p => p[1] === "od") || [0, 0, []])[2].filter(x => !x.done);
      if (!od.length) return;
      od.forEach(x => patchLocal(x.id, { day: today }));
      renderTodos();
      Promise.all(od.map(x => api({ op: "update", id: x.id, fields: { day: today } }))).catch(e => { alert("Not saved: " + e.message); refresh(); });
    };
    const dt = root.querySelector('.tbox[data-p="__dt"]');
    if (dt) {
      // group by top-level item: a done parent shows all its sub-todos, an open parent shows only the sub-todos finished today
      const top = new Map();
      doneTodayAll.forEach(x => { const p = x.parent ? D.todos.find(y => y.id === x.parent) : x; if (p && !top.has(p.id)) top.set(p.id, p); });
      const latest = p => Math.max(...[p, ...kidsOf(p.id)].filter(isToday).map(z => Date.parse(z.doneAt) || 0));
      [...top.values()].sort((x, y) => latest(y) - latest(x)).forEach(p => {
        const kids = isToday(p) ? kidsOf(p.id) : kidsOf(p.id).filter(isToday);
        dt.append(dtRow(p, false, kids.length));
        if (dtExpanded.has(p.id)) kids.forEach(k => dt.append(dtRow(k, true)));
      });
    }
    root.querySelectorAll(".filters button").forEach(b => (b.onclick = () => { listFilter = b.dataset.l; renderTodos(); }));
    wireNav();
    root.querySelectorAll(".sgi").forEach(el => {
      const id = el.dataset.id, op = o => () => { D.suggestions = (D.suggestions || []).filter(x => x.id !== id); renderTodos(); api({ op: o, id }).then(refresh).catch(e => { alert("Not saved: " + e.message); refresh(); }); };
      el.querySelector(".ok").onclick = op("approve"); el.querySelector(".no").onclick = op("dismiss");
    });
    $("tf").onsubmit = e => {
      e.preventDefault();
      const text = $("ttxt").value.trim(); if (!text) return;
      const day = $("tday").value || null, list = $("tlist").value.trim() || "inbox", bucket = $("tbk").value;
      const tmp = { id: "tmp" + Date.now(), text, day, done: false, list, bucket, created: nowIso(), tickets: (text.match(/\b(?:SKY|IUM|FY27|ROUT|DP|AC|DIS|PT|TM)-\d+\b/g) || []), repos: [], docs: [], source: { type: "manual" } };
      D.todos.push(tmp); renderTodos();
      api({ op: "add", text, day, list, bucket }).then(refresh).catch(e => { alert("Not saved: " + e.message); refresh(); });
    };
  }
  // ← / → browse days, t jumps back to today (only on the Do page, never while typing)
  document.addEventListener("keydown", e => {
    if ((shown !== "todos" && shown !== "briefs") || e.metaKey || e.ctrlKey || e.altKey) return;
    const a = document.activeElement;
    if (a && (a.isContentEditable || ["INPUT", "SELECT", "TEXTAREA"].includes(a.tagName))) return;
    if (shown === "briefs") { if (e.key === "ArrowLeft") briefStep("older"); else if (e.key === "ArrowRight") briefStep("newer"); else if (e.key === "t") briefStep("latest"); return; }
    if (e.key === "ArrowLeft") { viewDay = addDays(viewDay, -1); renderTodos(); }
    else if (e.key === "ArrowRight") { viewDay = addDays(viewDay, 1); renderTodos(); }
    else if (e.key === "t") { viewDay = today; renderTodos(); }
  });


  // ---------- automations ----------
  function overviewHtml(A) {
    const o = A.overview; if (!o) return "";
    const rows = xs => (xs || []).map(([k, v]) => `<div class="arow"><span class="k wide">${esc(k)}</span><span class="v">${esc(v)}</span></div>`).join("");
    return `<p class="anote">${esc(o.intro || "")}</p>
      <section class="aover"><h2>How they behave</h2>${rows(o.rules)}</section>
      <details class="aover"><summary>Where things are</summary>${rows(o.where)}</details>
      <details class="aover"><summary>Operating them</summary>${rows(o.operate)}</details>`;
  }
  function automationsPage() {
    const A = D.automations || { automations: [] };
    const daysLeft = e => e ? Math.ceil((new Date(e + "T23:59:59") - new Date()) / 864e5) : null;
    const fmt = t => t ? t.replace("T", " ") : "—";
    const docLinks = ids => (ids || []).map(i => docs[i] ? `<a class="chip" href="#/${i}">${esc(docs[i].title.slice(0, 40))}</a>` : `<span class="chip src">${esc(i)}</span>`).join("");
    const list = a => (a || []).map(x => `<li>${esc(x)}</li>`).join("");
    const order = { launchd: 0, "session-cron": 1, service: 2, script: 3, planned: 4 };
    const items = A.automations.slice().sort((a, b) => (order[a.kind] ?? 9) - (order[b.kind] ?? 9));
    const cards = items.map(a => {
      const left = daysLeft(a.expires);
      const warn = a.kind === "session-cron" ? `<div class="awarn">Session-only: stops when Claude Code exits${left != null ? `, and auto-expires in ${left} day${left === 1 ? "" : "s"} (${esc(a.expires)})` : ""}. Re-create it in a new session.</div>` : "";
      const row = (k, v) => v ? `<div class="arow"><span class="k">${k}</span><span class="v">${v}</span></div>` : "";
      return `<article class="acard ${esc(a.kind)}">
        <header><h3>${esc(a.name)}</h3><span class="kind">${esc(a.kind)}</span><span class="stat">${esc(a.status || "")}</span></header>
        ${warn}
        ${row("Does", esc(a.does || ""))}
        ${a.label ? row("Label", `<code>${esc(a.label)}</code>`) : ""}
        ${row("Schedule", esc(a.human || "") + (a.schedule ? ` <code>${esc(a.schedule)}</code>` : ""))}
        ${row("Next run", a.nextRun ? esc(fmt(a.nextRun)) : "")}
        ${row("Last run", a.lastRun ? esc(fmt(a.lastRun)) + (a.lastResult ? " · " + esc(a.lastResult) : "") : (a.kind === "session-cron" ? "never" : ""))}
        ${row("Runs in", esc(a.runsIn || ""))}
        ${row("Reads", a.reads ? `<ul>${list(a.reads)}</ul>` : "")}
        ${row("Writes", a.writes ? `<ul>${list(a.writes)}</ul>` : "")}
        ${row("Rules", esc(a.approval || ""))}
        ${row("Notes", esc(a.notes || ""))}
        ${row("Files", docLinks(a.docs))}
        ${a.jobId ? row("Job id", `<code>${esc(a.jobId)}</code>`) : ""}
        ${a.prompt ? `<details><summary>Prompt it runs</summary><pre><code>${esc(a.prompt)}</code></pre></details>` : ""}
        ${a.promptFile ? row("Prompt", `<code>${esc(a.promptFile)}</code>`) : ""}
      </article>`;
    }).join("");
    return `<h1>Automations</h1><div class="path">${items.length} listed · registry updated ${esc(fmt(A.updated))} · desk/automations/automations.json</div>
      ${overviewHtml(A)}${cards || "<p class='none'>Nothing scheduled.</p>"}`;
  }


  // ---------- product map: column browser (brain/st-product/graph.json via /api/graph) ----------
  let GR = null, GRload = null;
  const loadGraph = () => GRload || (GRload = fetch("/api/graph", { cache: "no-store" }).then(r => r.json()).then(g => (GR = g)));
  const ST_LABEL = { live: "live", cohort: "flag cohort", setting: "per org/tenant", deployed: "deployed", off: "off in prod", unreached: "no assistant sends it", test: "test only", demo: "demo only", unknown: "not in runtime" };
  const MAPID = "brain/st-product/map";
  const GROUPISH = new Set(["group", "view", "persona", "root"]);
  const TOP = ["atlas", "titanlens", "agentos"];
  const mapHref = path => "#/" + MAPID + (path.length ? "/" + path.map(encodeURIComponent).join("|") : "");
  const levelOf = k => !k ? "" : k === "product" ? "Product" : k === "catalogue" ? "Platform" : k === "capability" ? "Capability"
    : /role/.test(k) ? "Role" : /plugin/.test(k) ? "Plugin" : /skill/.test(k) ? "Skill" : /tool|action/.test(k) ? "Tool"
    : /code area/.test(k) ? "Code area" : /module/.test(k) ? "Module" : k;
  const mapGroupBy = () => localStorage.getItem("mapGroupBy") || "part";
  // children of a node as sections; grouping nodes become section titles, never rows
  function mapSections(id) {
    if (id === null) return [{ title: "", ids: TOP }];
    const n = GR.nodes[id]; if (!n) return [];
    const kids = id === "atlas" && mapGroupBy() === "persona" ? GR.nodes.bypersona.children : (n.children || []);
    const out = [], plain = [];
    const walk = (cid, prefix) => {
      const c = GR.nodes[cid]; if (!c) return;
      if (!GROUPISH.has(c.kind)) { if (prefix) out[out.length - 1].ids.push(cid); else plain.push(cid); return; }
      const title = prefix ? prefix + " · " + c.name : c.name;
      const direct = (c.children || []).filter(x => GR.nodes[x] && !GROUPISH.has(GR.nodes[x].kind));
      out.push({ title, ids: direct });
      (c.children || []).filter(x => GR.nodes[x] && GROUPISH.has(GR.nodes[x].kind)).forEach(x => walk(x, title));
    };
    kids.forEach(c => walk(c, ""));
    return (plain.length ? [{ title: "", ids: plain }] : []).concat(out.filter(s => s.ids.length));
  }
  // a path of real (non-group) ids; old single-id links resolve by walking parents
  function mapPath(rest) {
    if (!rest) return [];
    let p = rest.split("|").filter(x => GR.nodes[x]);
    if (p.length === 1 && !TOP.includes(p[0])) {
      const chain = []; const seen = new Set(); let cur = p[0];
      while (cur && GR.nodes[cur] && !seen.has(cur)) { seen.add(cur); if (!GROUPISH.has(GR.nodes[cur].kind)) chain.unshift(cur); cur = (GR.nodes[cur].parents || [])[0]; }
      p = chain;
    }
    return p;
  }
  function mapCol(parent, sel, path) {
    const secs = mapSections(parent); const all = secs.flatMap(s => s.ids);
    if (!all.length) return "";
    const kinds = {}; all.forEach(c => { const l = levelOf(GR.nodes[c].kind); kinds[l] = (kinds[l] || 0) + 1; });
    const head = Object.entries(kinds).sort((a, b) => b[1] - a[1]).map(e => e[0]).slice(0, 2).join(" / ");
    const row = c => { const n = GR.nodes[c]; const k = mapSections(c).reduce((a, s) => a + s.ids.length, 0);
      const line = n.example || n.what || n.note || "";
      return `<a class="mrow st-${esc(n.status || "none")}${c === sel ? " on" : ""}" href="${mapHref(path.concat(c))}" data-q="${esc((c + " " + n.name + " " + n.kind + " " + (n.status || "") + " " + (n.who || []).join(" ") + " " + line).toLowerCase())}" title="${esc(n.kind + (n.status ? " · " + (ST_LABEL[n.status] || n.status) : ""))}"><i></i><span class="mt"><b>${esc(n.name)}</b>${line ? `<em>${esc(line)}</em>` : ""}</span>${k ? `<u>${k}</u>` : ""}</a>`; };
    const groupToggle = parent === "atlas" ? `<span class="mgb">group: <a data-gb="part" class="${mapGroupBy() === "part" ? "on" : ""}">part</a> · <a data-gb="persona" class="${mapGroupBy() === "persona" ? "on" : ""}">persona</a></span>` : "";
    return `<div class="mcol" data-p="${esc(parent || "")}"><div class="mch">${esc(head)} <span>${all.length}</span>${groupToggle}</div>
      ${all.length > 20 ? `<input class="mfilter" placeholder="Filter ${all.length}…">` : ""}
      <div class="mlist">${secs.map(s => (s.title ? `<div class="msec">${esc(s.title)}</div>` : "") + s.ids.map(row).join("")).join("")}</div></div>`;
  }
  function mapDetail(id) {
    if (!id) {
      const c = GR.counts || {};
      return `<h2>Product map</h2><p class="mdd">Click left to right: product › part › role or assistant › plugin › skill › tool. Generated from code.</p>
        <div class="mdk">${Object.entries(c).map(([k, v]) => `<span>${esc(k)} <b>${v}</b></span>`).join("")}</div>`;
    }
    const n = GR.nodes[id];
    const row = (k, v) => v ? `<dt>${k}</dt><dd>${v}</dd>` : "";
    const also = (n.parents || []).filter(p => GR.nodes[p]).map(p => esc(GR.nodes[p].name));
    const inside = mapSections(id).reduce((a, s) => a + s.ids.length, 0);
    return `<h2>${esc(n.name)}</h2><div class="mdm">${esc(levelOf(n.kind))}${n.kind !== levelOf(n.kind) ? ` · ${esc(n.kind)}` : ""}${n.status ? ` <span class="mst st-${esc(n.status)}">${esc(ST_LABEL[n.status] || n.status)}</span>` : ""}</div>
      <dl>${row("Does", esc(n.what || "")) + row("Example", n.example ? `<i>${esc(n.example)}</i>` : "") + row("For", esc((n.who || []).join(", ").replace(/_/g, " "))) + row("Note", esc(n.note || "")) +
        row("Runs on", (n.tech || []).map(t => `<a class="chip" href="${esc(t.href)}">${esc(t.label)}</a>`).join(" ")) +
        row("Source", (n.src || []).map(s => s.url ? `<a href="${esc(s.url)}" target="_blank" rel="noopener">${esc(s.label)}</a>` : esc(s.label)).join("<br>")) +
        row("Inside", inside ? String(inside) : "") + row("Under", also.length > 1 ? also.join(", ") : "")}</dl>`;
  }
  function mapPage(rest) {
    if (!GR) { loadGraph().then(() => { if (currentId().startsWith(MAPID)) route(); }); return `<h1>Map</h1><p class="none">Loading…</p>`; }
    if (!GR.nodes.atlas) return `<h1>Map</h1><p class="none">No graph yet: run <code>python3 jobs/product-map/graph.py</code>.</p>`;
    const path = mapPath(rest);
    const cols = [mapCol(null, path[0], [])];
    path.forEach((id, i) => cols.push(mapCol(id, path[i + 1], path.slice(0, i + 1))));
    const crumbs = [`<a href="${mapHref([])}">Map</a>`].concat(path.map((c, i) => `<a href="${mapHref(path.slice(0, i + 1))}">${esc(GR.nodes[c].name)}</a>`)).join(" › ");
    const built = Object.entries(GR.built_from || {}).map(([r, s]) => `${r}@${s}`).join(" · ");
    return `<div class="mtop"><span class="crumbs">${crumbs}</span><span class="path">built from ${esc(built)}</span></div>
      <div class="mbrowse"><div class="mcols">${cols.join("")}</div><aside class="mdet">${mapDetail(path[path.length - 1])}</aside></div>`;
  }
  function wireMap(root, keep, keepX) {
    root.querySelectorAll(".mfilter").forEach(f => f.addEventListener("input", () => {
      const q = f.value.toLowerCase().trim(); const col = f.closest(".mcol");
      col.querySelectorAll(".mrow").forEach(r => { r.style.display = !q || q.split(/\s+/).every(w => r.dataset.q.includes(w)) ? "" : "none"; });
      col.querySelectorAll(".msec").forEach(s => { let e = s.nextElementSibling, any = false; while (e && !e.classList.contains("msec")) { if (e.style.display !== "none") any = true; e = e.nextElementSibling; } s.style.display = any ? "" : "none"; });
    }));
    root.querySelectorAll("[data-gb]").forEach(a => a.addEventListener("click", e => { e.preventDefault(); localStorage.setItem("mapGroupBy", a.dataset.gb); route(); }));
    // keep each column where it was; only scroll a column that is new, and only sideways if the new column is out of view
    root.querySelectorAll(".mcol").forEach(c => { const l = c.querySelector(".mlist"); if (keep && c.dataset.p in keep) l.scrollTop = keep[c.dataset.p]; else { const on = l.querySelector(".mrow.on"); if (on) l.scrollTop = on.offsetTop - l.clientHeight / 3; } });
    const cs = root.querySelector(".mcols"); if (cs) { if (keepX != null) cs.scrollLeft = keepX; const last = cs.lastElementChild; if (last && last.offsetLeft + last.offsetWidth > cs.scrollLeft + cs.clientWidth) cs.scrollLeft = last.offsetLeft + last.offsetWidth - cs.clientWidth; }
  }

  // ---------- routing ----------
  const anchorOf = () => { const h = decodeURIComponent(location.hash.replace(/^#\/?/, "")); const i = h.indexOf("#"); return i < 0 ? "" : h.slice(i + 1); };
  const currentId = () => decodeURIComponent(location.hash.replace(/^#\/?/, "")).split("#")[0] || (docs["brain/tasks"] ? "brain/tasks" : (D.docs[0] || {}).id);
  const editingNow = () => { const a = document.activeElement; return a && (a.isContentEditable || (a.tagName === "INPUT" && a.type === "text" && a.value) ); };
  let shown = null; // id@mtime currently rendered
  function route(keepScroll) { renderMain(keepScroll); mainBar(); }
  function renderMain(keepScroll) {
    const id = currentId();
    markActive();
    if (id === "todos") { document.title = "Do · titan-verum"; if (!(keepScroll && shown === "todos" && editingNow())) renderTodos(); $("conn").style.display = "none"; shown = "todos"; return; }
    if (id === "briefs") { document.title = "Briefs · titan-verum"; const y = window.scrollY; $("doc").innerHTML = briefsPage(); wireBriefs(); if (keepScroll && shown === "briefs") window.scrollTo(0, y); $("conn").style.display = "none"; shown = "briefs"; return; }
    if (id === MAPID || id.startsWith(MAPID + "/")) { const rest = id === MAPID ? "" : id.slice(MAPID.length + 1); const keep = {}; let keepX = null; if (shown && shown.startsWith(MAPID)) { document.querySelectorAll(".mcol").forEach(c => keep[c.dataset.p] = c.querySelector(".mlist").scrollTop); const cs = document.querySelector(".mcols"); keepX = cs && cs.scrollLeft; } $("doc").innerHTML = mapPage(rest); wireMap($("doc"), keep, keepX); const last = rest.split("|").pop(); document.title = ((GR && GR.nodes[last] || {}).name || "Map") + " · map · titan-verum"; if (!(keepScroll && shown === id)) window.scrollTo(0, 0); $("conn").style.display = "none"; shown = id; return; }
    if (id === "automations") { document.title = "Automations · titan-verum"; $("doc").innerHTML = automationsPage(); $("conn").style.display = "none"; shown = "automations"; return; }
    const d = docs[id];
    if (!d) { $("doc").innerHTML = `<h1>Not found</h1><p>${esc(id || "nothing here yet")}</p>`; $("conn").style.display = "none"; shown = null; return; }
    const sig = id + "@" + d.mtime + ":" + d.size;
    if (!(keepScroll && sig === shown)) {
      const y = window.scrollY;
      document.title = d.title + " · titan-verum";
      $("doc").innerHTML = `<div class="path">${esc(d.path)} · ${dl(d)}</div>${body(d)}`;
      $("doc").classList.toggle("dense", /^fleet\/[^/]+\/(runs|lessons)$/.test(id));   // run logs and lessons: tighter tables
      if (keepScroll && shown && shown.split("@")[0] === id) window.scrollTo(0, y); else window.scrollTo(0, 0);
      shown = sig;
    }
    foldTimeline($("doc")); wireDiagrams($("doc")); wireSources($("doc")); wireRefs($("doc")); wireLens($("doc"), anchorOf());
    const an = anchorOf(), el = an && document.getElementById(an);
    if (el && !keepScroll) { el.scrollIntoView({ block: "center" }); el.closest("li,tr,p")?.classList.add("hit"); }
    const cn = connections(d);
    $("conn").style.display = cn ? "" : "none";
    $("conn").innerHTML = cn;
  }

  // ---------- sources: "repo@sha `path`" → GitHub links ----------
  const GH = "https://github.com/servicetitan/";
  const SRC_RE = /\b([a-z0-9][a-z0-9._-]*[a-z0-9])@([0-9a-f]{7,40})\b/g;
  function ghPath(repo, sha, path) {
    path = path.trim().replace(/^\/+/, "");
    if (/[*{}]| /.test(path)) path = path.replace(/[^/]*[*{}].*$/, "");   // glob/brace → its folder
    const dir = !path || path.endsWith("/");
    return GH + repo + (dir ? "/tree/" : "/blob/") + sha + "/" + path.replace(/\/$/, "");
  }
  // "[n]" markers → the numbered Sources entry ("- [n] …" list item, usually in folded build notes).
  // Hover shows the source; click unfolds the notes and jumps to it.
  function wireRefs(root) {
    const items = {};
    root.querySelectorAll("li").forEach(li => {
      const f = li.firstChild, m = f && f.nodeType === 3 && f.nodeValue.match(/^\s*\[(\d+)\]\s/);
      if (m && !items[m[1]]) items[m[1]] = li;
    });
    if (!Object.keys(items).length) return;
    const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, {
      acceptNode: n => (n.parentElement.closest("a,pre,code,svg") || !/\[\d+\]/.test(n.nodeValue) ? NodeFilter.FILTER_REJECT : NodeFilter.FILTER_ACCEPT)
    });
    const nodes = []; while (walker.nextNode()) nodes.push(walker.currentNode);
    nodes.forEach(n => {
      const own = n.parentElement === Object.values(items).find(li => li.firstChild === n) && n;   // an entry's own leading "[n]"
      const text = n.nodeValue, frag = document.createDocumentFragment(); let last = 0, m;
      const re = /\[(\d+)\]/g;
      while ((m = re.exec(text))) {
        if (!items[m[1]] || (own && m.index === text.search(/\[/))) continue;
        frag.append(text.slice(last, m.index));
        const a = document.createElement("a");
        a.className = "ref"; a.dataset.ref = m[1]; a.textContent = m[0];
        a.title = items[m[1]].textContent.replace(/^\s*\[\d+\]\s*/, "").slice(0, 300);
        frag.append(a); last = m.index + m[0].length;
      }
      if (!last) return;
      frag.append(text.slice(last)); n.replaceWith(frag);
    });
    Object.entries(items).forEach(([k, li]) => (li.dataset.src = k));
  }
  document.addEventListener("click", e => {
    const a = e.target.closest && e.target.closest("a.ref");
    if (!a) return;
    const scope = a.closest("#doc, .pdoc") || document, li = scope.querySelector(`li[data-src="${a.dataset.ref}"]`);
    if (!li) return;
    for (let p = li.closest("details"); p; p = p.parentElement.closest("details")) p.open = true;
    li.scrollIntoView({ block: "center", behavior: "smooth" });
    li.classList.remove("flash"); void li.offsetWidth; li.classList.add("flash");
  });
  function wireSources(root) {
    const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, {
      acceptNode: n => (n.parentElement.closest("a,pre,svg,code") ? NodeFilter.FILTER_REJECT : new RegExp(SRC_RE.source).test(n.nodeValue) ? NodeFilter.FILTER_ACCEPT : NodeFilter.FILTER_REJECT)
    });
    const nodes = []; while (walker.nextNode()) nodes.push(walker.currentNode);
    nodes.forEach(n => {
      SRC_RE.lastIndex = 0;
      const frag = document.createDocumentFragment(); let last = 0, m, lastRef = null;
      const text = n.nodeValue;
      while ((m = SRC_RE.exec(text))) {
        frag.append(text.slice(last, m.index));
        const a = document.createElement("a");
        a.href = GH + m[1] + "/tree/" + m[2]; a.target = "_blank"; a.className = "src"; a.textContent = m[0];
        a.title = "Open " + m[1] + " at " + m[2] + " on GitHub";
        frag.append(a); last = m.index + m[0].length; lastRef = [m[1], m[2]];
      }
      frag.append(text.slice(last));
      const next = n.nextSibling;
      n.replaceWith(frag);
      // the code span right after "repo@sha " is the path in that repo
      if (lastRef && next && next.nodeType === 1 && next.tagName === "CODE" && /^\s*$/.test(text.slice(last)) && /^[\w.\-\/*{},]+$/.test(next.textContent)) {
        const a = document.createElement("a");
        a.href = ghPath(lastRef[0], lastRef[1], next.textContent); a.target = "_blank"; a.className = "src";
        a.title = "Open this file on GitHub at " + lastRef[1];
        next.replaceWith(a); a.append(next);
      }
    });
  }

  // ---------- diagrams: wide invisible hit area per arrow, highlight on hover ----------
  let hlSeq = 0;
  // Diagrams are laid out by the generators for a proportional font; the site draws them in mono, which is wider.
  // After fonts load, a label that no longer fits its box is compressed to the box width (SVG textLength).
  // Labels that fit are left alone.
  function fitDiagramText(svg) {
    const W = svg.viewBox.baseVal.width;
    const rects = [...svg.querySelectorAll("rect")].map(r => r.getBBox()).filter(b => b.width < W * 0.9 && b.height > 10);
    svg.querySelectorAll("text").forEach(t => {
      if (t.hasAttribute("textLength")) return;
      const b = t.getBBox(); if (!b.width) return;
      const anchor = getComputedStyle(t).textAnchor, x = parseFloat(t.getAttribute("x"));
      if (isNaN(x)) return;
      const cx = anchor === "middle" ? x : anchor === "end" ? x - 2 : x + 2, cy = b.y + b.height / 2;   // the anchor point sits inside the label's own box
      const box = rects.filter(r => cx >= r.x && cx <= r.x + r.width && cy >= r.y && cy <= r.y + r.height)
                       .sort((a, c) => a.width * a.height - c.width * c.height)[0];
      const left = box ? box.x + 3 : 0, right = box ? box.x + box.width - 3 : W;
      if (b.x >= left - 1 && b.x + b.width <= right + 1) return;
      const room = anchor === "middle" ? 2 * Math.min(x - left, right - x) : anchor === "end" ? x - left : right - x;
      if (room > 10 && room < b.width) { t.setAttribute("textLength", room.toFixed(1)); t.setAttribute("lengthAdjust", "spacingAndGlyphs"); }
    });
  }
  // Timeline is history: fold it so the page reads as the story
  function foldTimeline(root) {
    const h = [...root.querySelectorAll("h2")].find(x => x.textContent.trim() === "Timeline");
    if (!h || h.closest("details")) return;
    const det = document.createElement("details"), sum = document.createElement("summary");
    det.className = "fold"; h.before(det); det.append(sum); sum.append(h);
    while (det.nextSibling && det.nextSibling.nodeName !== "H2") det.append(det.nextSibling);
  }
  function wireDiagrams(root) {
    // fixed-size arrowheads (not scaled by stroke width) + an orange copy for the hovered arrow
    root.querySelectorAll(".diagram svg").forEach(svg => {
      if (svg.dataset.wired) return; svg.dataset.wired = "1";
      document.fonts.ready.then(() => fitDiagramText(svg));
      const ms = [...svg.querySelectorAll("marker")];
      ms.forEach(m => { m.setAttribute("markerUnits", "userSpaceOnUse"); m.setAttribute("markerWidth", "9"); m.setAttribute("markerHeight", "9"); });
      if (ms[0]) {
        const hl = ms[0].cloneNode(true); hl.id = "hlmk" + (++hlSeq);
        hl.querySelectorAll("path").forEach(x => x.setAttribute("fill", "#d9480f"));
        ms[0].parentNode.append(hl); svg.dataset.hlMarker = hl.id;
      }
    });
    root.querySelectorAll(".diagram svg path.ln").forEach(p => {
      if (p.dataset.wired) return; p.dataset.wired = "1";
      const hit = p.cloneNode(true);
      hit.removeAttribute("class"); hit.setAttribute("class", "hitln");
      p.parentNode.insertBefore(hit, p.nextSibling);
      const mk = p.ownerSVGElement.dataset.hlMarker;
      hit.addEventListener("mouseenter", () => { p.classList.add("ln-hover"); if (mk) p.style.markerEnd = `url(#${mk})`; });
      hit.addEventListener("mouseleave", () => { p.classList.remove("ln-hover"); p.style.markerEnd = ""; });
    });
  }

  // ---------- product lens: chips above a diagram with data-lens; #p-<key> preselects ----------
  function wireLens(root, an) {
    root.querySelectorAll(".diagram svg[data-lens]").forEach(svg => {
      const wrap = svg.closest(".diagram");
      if (wrap.previousElementSibling?.classList.contains("lens")) return;
      const items = svg.dataset.lens.split(",").map(x => x.split(":"));
      const bar = document.createElement("div"); bar.className = "lens";
      bar.innerHTML = '<span class="lenslab">Product:</span>' + items.map(([k, n]) => `<button data-k="${k}">${esc(n)}</button>`).join("");
      wrap.parentNode.insertBefore(bar, wrap);
      const els = [...svg.querySelectorAll("[data-p]")];
      const set = k => {
        bar.querySelectorAll("button").forEach(b => b.classList.toggle("on", b.dataset.k === k));
        svg.classList.toggle("lensed", !!k);
        els.forEach(e => e.classList.toggle("lin", !!k && e.dataset.p.split(" ").includes(k)));
        // arrows' hit clones follow their path
        svg.querySelectorAll("path.ln").forEach(p => p.nextElementSibling?.classList.toggle("lin", p.classList.contains("lin")));
      };
      bar.addEventListener("click", e => { const b = e.target.closest("button"); if (!b) return; set(b.classList.contains("on") ? "" : b.dataset.k); });
      const pre = an && an.startsWith("p-") ? an.slice(2) : "";
      if (pre && items.some(([k]) => k === pre)) { set(pre); bar.scrollIntoView({ block: "start" }); }
    });
  }

  // ---------- panes: the main page is pane 1; Alt-click a page link opens it as a pane to the right ----------
  // At most 3 panes: a 4th replaces the third. Plain click navigates the pane it was clicked in; Cmd-click stays a new tab.
  // Side panes are kept in localStorage ("panes": list of "id#anchor"), so they survive a reload.
  const MAXP = 2;   // side panes beside the main page
  let panes = [];
  try { panes = JSON.parse(localStorage.getItem("panes") || "[]"); } catch (e) {}
  if (!Array.isArray(panes)) panes = [];
  if (!panes.length && localStorage.getItem("peek")) panes = [localStorage.getItem("peek")];   // the old single side panel
  localStorage.removeItem("peek");
  panes = panes.filter(t => typeof t === "string" && t).slice(0, MAXP);
  const savePanes = () => localStorage.setItem("panes", JSON.stringify(panes));
  const paneEl = () => {
    const el = document.createElement("aside"); el.className = "pane";
    el.innerHTML = '<div class="panebar"><span class="ptitle"></span><a class="popen" title="Make this the main page">↗</a><button class="px" title="Close (Esc closes the last pane)">×</button></div><article class="pdoc"></article>';
    return el;
  };
  // re-renders only a pane whose page or file changed; keeps its scroll when only the file changed
  function renderPane(i) {
    const el = $("panes").children[i], t = panes[i], [id, an] = t.split("#"), d = docs[id];
    const sig = t + "@" + (d ? d.mtime + ":" + d.size : "none");
    if (el.dataset.sig === sig) return;
    const same = el.dataset.t === t, y = el.scrollTop, doc = el.querySelector(".pdoc"), ti = el.querySelector(".ptitle");
    ti.textContent = d ? d.title : id; ti.title = d ? d.path : "";
    el.querySelector(".popen").href = "#/" + t;
    doc.innerHTML = d ? `<div class="path">${esc(d.path)} · ${dl(d)}</div>${body(d)}` : `<h1>Not found</h1><p>${esc(id)}</p>`;
    foldTimeline(doc); wireDiagrams(doc); wireSources(doc); wireRefs(doc); wireLens(doc, an);
    el.dataset.sig = sig; el.dataset.t = t;
    if (same) { el.scrollTop = y; return; }
    const hit = an && doc.querySelector("#" + CSS.escape(an));
    el.scrollTop = 0;
    if (hit) { el.scrollTop = hit.getBoundingClientRect().top - el.getBoundingClientRect().top - el.clientHeight / 3; hit.closest("li,tr,p")?.classList.add("hit"); }
  }
  function renderPanes() {
    const box = $("panes");
    while (box.children.length > panes.length) box.lastElementChild.remove();
    while (box.children.length < panes.length) box.append(paneEl());
    panes.forEach((t, i) => renderPane(i));
    document.body.dataset.panes = panes.length + 1;
    document.body.classList.toggle("multi", panes.length > 0);
    mainBar();
  }
  function mainBar() {
    $("mainbar").hidden = !panes.length;
    $("mtitle").textContent = document.title.replace(/ · titan-verum$/, "");
  }
  function openPane(target) {
    if (panes.length < MAXP) panes.push(target); else panes[MAXP - 1] = target;
    savePanes(); renderPanes();
  }
  function closePane(i) { panes.splice(i, 1); $("panes").children[i].remove(); savePanes(); renderPanes(); }
  const paneIndex = el => { const p = el.closest(".pane"); return p ? [...$("panes").children].indexOf(p) : -1; };
  document.addEventListener("click", e => {
    const a = e.target.closest("a"); if (!a) return;
    const href = a.getAttribute("href") || a.getAttribute("xlink:href") || "";
    if (!href.startsWith("#/") || e.metaKey || e.ctrlKey || e.shiftKey) return;
    const target = decodeURIComponent(href.slice(2)), i = paneIndex(a);
    if (a.classList.contains("popen")) { e.preventDefault(); closePane(i); location.hash = href; return; }   // move the pane into the main page
    if (!docs[target.split("#")[0]]) return;   // Do, Briefs, Map…: navigate the main page
    if (e.altKey) { e.preventDefault(); openPane(target); return; }
    if (i >= 0) { e.preventDefault(); panes[i] = target; savePanes(); renderPane(i); }   // navigate inside this pane
  }, true);
  $("panes").addEventListener("click", e => { const x = e.target.closest(".px"); if (x) closePane(paneIndex(x)); });
  // closing the main page: the next pane becomes the main page
  $("mainx").addEventListener("click", () => { const t = panes[0]; closePane(0); location.hash = "#/" + t; });
  document.addEventListener("keydown", e => { if (e.key === "Escape" && panes.length && !editingNow()) closePane(panes.length - 1); });

  // ---------- live updates + drag-and-drop upload ----------
  function setLive(on) { const e = $("live"); if (e) { e.className = on ? "on" : ""; e.title = on ? "live: new files appear automatically" : "static snapshot or disconnected"; } }
  async function refresh() {
    try {
      D = await (await fetch("/api/data", { cache: "no-store" })).json();
      index(); buildTree(); $("built").textContent = "updated " + D.built.slice(11); route(true); renderPanes();
    } catch (e) { setLive(false); }
  }
  if (LIVE) {
    const es = new EventSource("/api/events");
    es.onopen = () => setLive(true);
    es.onmessage = refresh;
    es.onerror = () => setLive(false);
    let depth = 0;
    const veil = $("drop");
    // Only file drags from outside the page open the upload veil; dragging a todo must pass through untouched.
    const hasFiles = e => e.dataTransfer && [...(e.dataTransfer.types || [])].includes("Files");
    window.addEventListener("dragenter", e => { if (!hasFiles(e)) return; e.preventDefault(); depth++; veil.classList.add("on"); });
    window.addEventListener("dragleave", e => { if (!hasFiles(e)) return; if (--depth <= 0) { depth = 0; veil.classList.remove("on"); } });
    window.addEventListener("dragover", e => { if (hasFiles(e)) e.preventDefault(); });
    window.addEventListener("drop", async e => {
      if (!hasFiles(e)) return;
      e.preventDefault(); depth = 0; veil.classList.remove("on");
      let last;
      for (const f of e.dataTransfer.files) {
        const r = await fetch("/api/upload?name=" + encodeURIComponent(f.name), { method: "POST", headers: { "X-Requested-With": "brain-site" }, body: f });
        if (r.ok) last = (await r.json()).saved;
      }
      if (last) { await refresh(); const d = D.docs.find(x => x.path === last); if (d) location.hash = "#/" + d.id; }
    });
  } else setLive(false);

  marked.setOptions({ gfm: true, breaks: false });
  index();
  $("built").textContent = (LIVE ? "updated " : "snapshot ") + D.built.slice(LIVE ? 11 : 0);
  buildTree();
  window.addEventListener("hashchange", () => route(false));
  route(false);
  renderPanes();
})();
