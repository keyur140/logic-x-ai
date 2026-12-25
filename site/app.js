// Logic x AI study (logicxai) — KP26 Research Lab
// Author: KEYUR SHAILESHKUMAR PATEL, KP26 Research Lab (independent). ORCID: https://orcid.org/0009-0008-5261-043X
// Conducted independently; not an official Brunel University London project.
// License: AGPL-3.0-only, or commercial licence (see COMMERCIAL.md).
//
// The live page: 1) the newest counts, written by .github/workflows/live-progress.yml, 2) the example puzzle,
// 3) the file check. Everything runs in the visitor's browser. Nothing is sent or stored.
'use strict';

const REPO = 'keyur140/logic-x-ai';
const RAW = `https://raw.githubusercontent.com/${REPO}/main/`;
const COUNTS = [`https://raw.githubusercontent.com/wiki/${REPO}/progress.json`, 'progress.json'];   // live, then the copy made when this page was published
const FROZEN_LIST = 'e0d97379be5252a96baa7fd2b8e75043bcba49228a5a984352d3bb493020b00e';       // freeze/FREEZE.json, version 0.3.0
const REGISTERED_LIST = '0aa24d027533cb9dda729a9fe54f5d122c0bf33f1bf49ae274ebf46fca36c909';   // published with the OSF registration 6H89J
const FROZEN_FOLDERS = /^(src|configs|tests|scripts|preregistration|docs|exploratory_synthetic)\//;
const NOT_STUDY = /(^|\/)(__pycache__|\.pytest_cache|freeze)\/|\.pyc$|\.egg-info/;             // the same rule as src/logicxai/freeze.py

const $ = id => document.getElementById(id);
const num = n => n.toLocaleString('en-GB');
function el(tag, text, cls) {
  const e = document.createElement(tag);
  if (text !== undefined) e.textContent = text;
  if (cls) e.className = cls;
  return e;
}
const when = iso => new Date(iso).toLocaleString('en-GB', { day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit' });

/* ---------- 1. counts ---------- */
async function getJson(url) {
  const r = await fetch(url, { cache: 'no-cache' });
  if (!r.ok) throw new Error(`${url}: ${r.status}`);
  return r.json();
}
function meter(share) {
  const m = el('div', undefined, 'meter'), fill = el('i');
  fill.style.width = `${Math.min(100, 100 * share)}%`;
  m.append(fill);
  return m;
}
function showCounts(d) {
  const share = m => m.answers / m.wanted, percent = m => m.complete ? 100 : Math.floor(100 * share(m));
  $('percent').textContent = `${d.percent}%`;
  $('answers').textContent = `${num(d.answers)} of ${num(d.answers_wanted)} answers`;
  $('meter').firstElementChild.style.width = `${d.percent}%`;
  $('meter').setAttribute('aria-label', `${d.percent}% of all answers are in`);
  $('complete').textContent = `${d.models_complete} of ${d.models} models are complete.`;
  $('counted').textContent = `Counted ${when(d.updated)}, your time.`;
  const open = d.per_model.filter(m => !m.complete).sort((a, b) => share(b) - share(a));
  const done = d.per_model.filter(m => m.complete).sort((a, b) => a.size_b - b.size_b);
  $('open-title').textContent = open.length ? `Still running: ${open.length}` : 'All models are complete';
  $('open').replaceChildren(...open.map(m => {
    const li = el('li');
    li.append(el('b', m.name), el('span', `${percent(m)}%`, 'n'), meter(share(m)),
      el('small', `${num(m.answers)} of ${num(m.wanted)} answers · size ${m.size_b}B · ${m.where}`));
    return li;
  }));
  $('done-title').textContent = `Complete: ${done.length}`;
  $('done').replaceChildren(...done.map(m => el('li', `${m.name} (${m.size_b}B)`)));
  $('rows').replaceChildren(...[...open, ...done].map(m => {
    const tr = el('tr');
    tr.append(el('td', m.name), el('td', `${m.size_b}B`, 'n'), el('td', m.where), el('td', num(m.answers), 'n'), el('td', `${percent(m)}%`, 'n'));
    return tr;
  }));
}
async function counts() {
  const got = (await Promise.allSettled(COUNTS.map(getJson))).filter(r => r.status === 'fulfilled').map(r => r.value);
  if (got.length) return showCounts(got.reduce((a, b) => (a.updated >= b.updated ? a : b)));
  $('percent').textContent = '?';
  $('answers').replaceChildren('The newest count could not be loaded. It is also ',
    Object.assign(el('a', 'on the wiki'), { href: `https://github.com/${REPO}/wiki/Live-progress` }), '.');
}

/* ---------- 2. puzzle ---------- */
const SLIP = 'Step 6 is the slip. Statement 1 only says what happens when the tap is running. The tap is not running, so statement 1 says nothing about the box. The right answer is UNKNOWN.';
function puzzle() {
  const steps = [...document.querySelectorAll('#stepsai button')], tell = $('tell');
  const solve = start => {
    steps.forEach(b => { b.className = b.dataset.slip ? 'slip' : 'fine'; b.disabled = true; });
    $('feedback').replaceChildren(el('b', start), SLIP, el('br'), 'The study asks: do models that reason well notice this more often, and is that why they gain more from AI?');
    tell.hidden = true;
  };
  steps.forEach((b, i) => b.addEventListener('click', () => {
    if (b.dataset.slip) return solve('You caught it! ');
    b.className = 'fine';
    $('feedback').replaceChildren(el('b', `Step ${i + 1}: `), b.dataset.say, ' Try another one.');
  }));
  tell.addEventListener('click', () => solve(''));
}

/* ---------- 3. file check ---------- */
async function bytes(path) {
  const r = await fetch(RAW + path.split('/').map(encodeURIComponent).join('/'), { cache: 'no-cache' });
  if (!r.ok) throw new Error(`${path}: ${r.status}`);
  return r.arrayBuffer();
}
async function sha256(buffer) {
  const d = new Uint8Array(await crypto.subtle.digest('SHA-256', buffer));
  return Array.from(d, b => b.toString(16).padStart(2, '0')).join('');
}
const parse = buffer => JSON.parse(new TextDecoder().decode(buffer));
const same = (a, b) => JSON.stringify(Object.entries(a).sort()) === JSON.stringify(Object.entries(b).sort());

async function checkFiles() {
  const results = $('results'), bar = $('checkbar'), run = $('run');
  const say = (kind, ...parts) => { const li = el('li', undefined, kind); li.append(...parts); results.append(li); return li; };
  run.disabled = true;
  results.replaceChildren();
  $('filerows').replaceChildren();
  $('files').hidden = true;
  bar.hidden = false;
  bar.firstElementChild.style.width = '0';
  const note = say('wait', 'Loading the frozen list…');
  try {
    const listBytes = await bytes('freeze/FREEZE.json'), list = parse(listBytes), names = Object.keys(list.files).sort();
    const found = {}, failed = [];
    let next = 0, ready = 0;
    const worker = async () => {
      while (next < names.length) {
        const name = names[next++];
        for (let attempt = 1; ; attempt++) {
          try { found[name] = await sha256(await bytes(name)); break; } catch (e) { if (attempt === 3) { failed.push(name); break; } }
        }
        note.textContent = `${++ready} of ${names.length} files checked`;
        bar.firstElementChild.style.width = `${100 * ready / names.length}%`;
      }
    };
    await Promise.all(Array.from({ length: 8 }, worker));
    note.remove();
    const wrong = names.filter(n => n in found && found[n] !== list.files[n]);
    if (wrong.length) say('bad', `${wrong.length} of ${names.length} files differ from the frozen list: ${wrong.join(', ')}`);
    else if (!failed.length) say('', `All ${names.length} frozen files match their fingerprint.`);
    if (failed.length) say('wait', `${failed.length} files could not be loaded. Please try again later: ${failed.join(', ')}`);

    try {
      const tree = await getJson(`https://api.github.com/repos/${REPO}/git/trees/main?recursive=1`);
      const extra = tree.tree.filter(f => f.type === 'blob' && FROZEN_FOLDERS.test(f.path) && !NOT_STUDY.test(f.path) && !(f.path in list.files)).map(f => f.path);
      if (extra.length) say('bad', `Files were added to the frozen folders: ${extra.join(', ')}`);
      else say('', 'No file was added to the frozen folders.');
    } catch { say('wait', 'GitHub did not answer the question if a file was added. Please try again in an hour.'); }

    const listHash = await sha256(listBytes);
    if (listHash === FROZEN_LIST) say('', 'The list itself is the one that was frozen on 4 December 2026, version 0.3.0: ', el('code', listHash));
    else say('bad', 'The list itself is not the one of version 0.3.0: ', el('code', listHash));

    const regBytes = await bytes('freeze/FREEZE_v0.2.1_registered.json'), regHash = await sha256(regBytes);
    if (regHash === REGISTERED_LIST && same(parse(regBytes).registered_items, list.registered_items)) {
      const osf = Object.assign(el('a', 'OSF registration'), { href: 'https://osf.io/6h89j/' });
      say('', 'All 7 question sets are the registered ones. The list that was registered on 27 November 2026 has the same fingerprint here as in the ', osf, ': ', el('code', regHash));
    } else say('bad', 'The question sets or the registered list differ: ', el('code', regHash));

    $('filerows').replaceChildren(...names.map(n => {
      const tr = el('tr'), code = el('td');
      code.append(el('code', found[n] || 'not loaded'));
      tr.append(el('td', !found[n] ? '…' : found[n] === list.files[n] ? '✓' : '✗'), el('td', n), code);
      return tr;
    }));
    $('files').hidden = false;
  } catch (e) {
    note.remove();
    say('wait', 'The files could not be loaded. Please check your connection and try again.');
  }
  bar.hidden = true;
  run.disabled = false;
  run.textContent = 'Check again';
}

counts();
puzzle();
$('run').addEventListener('click', checkFiles);
