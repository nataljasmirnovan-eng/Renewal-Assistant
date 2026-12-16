// Build site/index.html: a page to read every contract and download its Word file.
// The .docx files themselves are published next to the page under docx/<account>/<file>.docx.
import { readdirSync, readFileSync, writeFileSync, mkdirSync, existsSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
import { marked } from 'marked';

const root = join(dirname(fileURLToPath(import.meta.url)), '..');
const src = join(root, 'data', 'contracts');

const ACCOUNTS = {
  '01-nordhafen-logistik': { name: 'Nordhafen Logistik GmbH', meta: 'Germany · EUR 84,000 a year' },
  '02-brightwater-health': { name: 'Brightwater Health Partners Ltd', meta: 'United Kingdom · GBP 56,400 a year' },
  '03-calloway-retail': { name: 'Calloway Retail Group, Inc.', meta: 'United States · USD 137,891.25 a year', flag: 'Amendment and PO mismatch' },
  '04-vesterlund-energi': { name: 'Vesterlund Energi AS', meta: 'Norway · EUR 101,000 a year', flag: 'SLA breach' },
  '05-kestrel-learning': { name: 'Kestrel Learning B.V.', meta: 'Netherlands · EUR 19,200 a year' },
};

// Map of "docx/<account>/<file>.docx" (and "all.zip") -> uploaded asset url, written after upload.
const assetsFile = join(root, 'site', 'assets.json');
const URLS = existsSync(assetsFile) ? JSON.parse(readFileSync(assetsFile, 'utf8')) : {};

const esc = s => s.replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]);
const docTitle = md => (md.match(/^# (.+)$/m) || [, 'Document'])[1];

let sections = '';
const files = [];
for (const [slug, a] of Object.entries(ACCOUNTS)) {
  const docs = readdirSync(join(src, slug)).filter(f => f.endsWith('.md')).sort();
  let rows = '';
  for (const f of docs) {
    const md = readFileSync(join(src, slug, f), 'utf8');
    const path = `docx/${slug}/${f.replace(/\.md$/, '.docx')}`;
    const fname = `${a.name.split(' ')[0]} - ${f.replace(/\.md$/, '.docx')}`;
    
    rows += `<details class="doc"><summary><span class="dt">${esc(docTitle(md))}</span>
<button class="dl" type="button" data-url="${esc(URLS[path] || '')}" data-name="${esc(fname)}">Download .docx</button></summary>
<article class="paper">${marked.parse(md)}</article></details>`;
  }
  sections += `<section class="acct" id="${slug.slice(3)}"><header><h2>${esc(a.name)}</h2><p>${esc(a.meta)}${a.flag ? ` <span class="flag">${esc(a.flag)}</span>` : ''}</p></header>${rows}</section>`;
}

const html = `<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Renewal Assistant contracts</title>
<meta name="claude:search" content="A library of 19 fictional SaaS contract documents for five sample customer accounts: master subscription agreements, order forms, service level agreements, an amendment, a purchase order, a service report and a customer letter. Each document can be read in the page and downloaded as a Word file, or all of them together as a zip. Laid out like a document archive with one section per account.">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600&family=Source+Serif+4:wght@400;600&display=swap" rel="stylesheet">
<style>
:root{color-scheme:light dark;--bg:light-dark(#fff,#10191e);--ink:light-dark(#121212,#e9eef1);--mute:light-dark(#555,#9fb0ba);--red:#e3120b;--slate:light-dark(#2e6f8e,#7fb6d0);--panel:light-dark(#e3ecf0,#18262e);--rule:light-dark(#cfd8dd,#2a3a44);--paper:light-dark(#fff,#0c1418)}
:root[data-theme=light]{color-scheme:light}:root[data-theme=dark]{color-scheme:dark}
*{box-sizing:border-box;min-width:0}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 Inter,system-ui,sans-serif;overflow-x:clip}
.wrap{max-width:1000px;margin:0 auto;padding:0 20px}
.top{border-bottom:1px solid var(--rule);padding:28px 0 30px}
.tab{display:inline-block;background:var(--red);color:#fff;font-weight:600;font-size:14px;padding:4px 10px;margin-bottom:18px}
h1{font:600 clamp(32px,5vw,48px)/1.05 'Source Serif 4',Georgia,serif;margin:0 0 12px}
.lede{max-width:65ch;margin:0 0 20px;color:var(--mute)}
.all{display:flex;flex-wrap:wrap;gap:12px;align-items:center}
button{font:600 15px/1 Inter,system-ui,sans-serif;border-radius:4px;cursor:pointer;min-height:44px;padding:0 16px}
button:focus-visible,summary:focus-visible{outline:3px solid var(--slate);outline-offset:2px}
.big{background:var(--red);color:#fff;border:0;font-size:16px;padding:0 22px}
.dl{background:transparent;color:var(--slate);border:1.5px solid var(--slate);flex:none}
.dl:hover{background:var(--slate);color:var(--bg)}
#msg{font-size:14px;color:var(--mute)}
.acct{padding:30px 0;border-bottom:1px solid var(--rule)}
.acct header{margin-bottom:12px}
h2{font:600 26px/1.15 'Source Serif 4',Georgia,serif;margin:0 0 4px}
.acct header p{margin:0;color:var(--mute);font-size:15px}
.flag{display:inline-block;background:var(--red);color:#fff;font-size:13px;font-weight:600;padding:2px 8px;margin-left:6px;border-radius:3px}
.doc{background:var(--panel);margin:8px 0;border-radius:4px}
summary{display:flex;align-items:center;gap:12px;padding:10px 12px 10px 16px;cursor:pointer;list-style:none}
summary::-webkit-details-marker{display:none}
summary::before{content:'';width:8px;height:8px;border-right:2px solid var(--ink);border-bottom:2px solid var(--ink);transform:rotate(-45deg);flex:none;transition:transform .15s}
details[open] summary::before{transform:rotate(45deg)}
.dt{flex:1;font-weight:600}
.paper{background:var(--paper);margin:0 12px 12px;padding:24px clamp(16px,4vw,44px);font:16px/1.6 'Source Serif 4',Georgia,serif;border:1px solid var(--rule);overflow-x:auto}
.paper h1{font-size:28px}.paper h2{font-size:19px;margin:24px 0 6px}
.paper table{border-collapse:collapse;width:100%;font:14px/1.4 Inter,system-ui,sans-serif;margin:10px 0}
.paper th,.paper td{border:1px solid var(--rule);padding:6px 8px;text-align:left;vertical-align:top}
.paper th{background:var(--panel)}
.paper blockquote{margin:0 0 16px;padding:8px 12px;border:1px dashed var(--red);font:13px/1.45 Inter,system-ui,sans-serif;color:var(--mute)}
.note{font-size:14px;color:var(--mute);padding:24px 0 40px}
.hide{display:none}
@media(prefers-reduced-motion:reduce){summary::before{transition:none}}
</style></head><body>
<div class="top"><div class="wrap">
<span class="tab">Renewal Assistant · sample data</span>
<h1>Contract set: 5 accounts, 19 documents</h1>
<p class="lede">Fictional contracts between Lumora Analytics GmbH and five customers. Click a document to read it, or download the Word files to upload to your contract tool.</p>
<div class="all"><button class="big dl" id="all" type="button" data-url="${esc(URLS['all.zip'] || '')}" data-name="Lumora contracts (Word).zip">Download all 19 Word files (.zip)</button><span id="msg">Checking whether downloads are available…</span></div>
</div></div>
<main class="wrap">${sections}
<p class="note">All companies, people, addresses and figures are invented for the capstone project.</p></main>
<script>
{
  const msg = document.getElementById('msg');
  const say = t => { msg.textContent = t; };
  let dl = null;
  const busy = new Set();

  async function save(filename, data) {
    try { await dl.save({ filename, data }); say('Saved ' + filename + '.'); }
    catch (e) {
      const c = e && e.code;
      if (c === 'declined') say('Download cancelled.');
      else if (c === 'rate_limited') say('Another download is waiting for confirmation. Try again in a moment.');
      else if (c === 'host_unavailable') say('This app cannot save files. Open the page in a browser to download.');
      else say('The download did not work here (' + (c || 'error') + ').');
    }
  }
  document.addEventListener('click', async ev => {
    const b = ev.target.closest('button');
    if (!b || !dl) return;
    ev.preventDefault();
    if (busy.has(b)) return;
    busy.add(b);
    try {
      if (b.dataset.url) {
        say('Fetching ' + b.dataset.name + '…');
        const r = await fetch(b.dataset.url);
        if (!r.ok) throw new Error('Could not load ' + b.dataset.name);
        await save(b.dataset.name, await r.blob());
      }
    } catch (e) { say(e.message); }
    finally { busy.delete(b); }
  });

  const ui = on => document.querySelectorAll('.dl').forEach(x => x.classList.toggle('hide', !on || !x.dataset.url));
  ui(false);
  if (window.claude && window.claude.use) {
    window.claude.use('downloads').then(d => {
      dl = d;
      ui(!!d);
      say(d ? '' : 'Downloads are not available in this view. Open the page on claude.ai, signed in, to download.');
    });
  } else say('Downloads are not available in this view. Open the page on claude.ai, signed in, to download.');
}
</script></body></html>`;

mkdirSync(join(root, 'site'), { recursive: true });
writeFileSync(join(root, 'site', 'index.html'), html);
console.log('site/index.html', files.length, 'files');
