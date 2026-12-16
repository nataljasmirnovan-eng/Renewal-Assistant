// Render every contract in data/contracts/**.md to a PDF beside it (data/contracts-pdf/...).
import { readdirSync, readFileSync, mkdirSync } from 'node:fs';
import { join, dirname, relative } from 'node:path';
import { fileURLToPath } from 'node:url';
import { createRequire } from 'node:module';
import { marked } from 'marked';

const require = createRequire(import.meta.url);
const { chromium } = require('playwright');
const root = join(dirname(fileURLToPath(import.meta.url)), '..');
const src = join(root, 'data', 'contracts');
const dst = join(root, 'data', 'contracts-pdf');

const css = `
  body { font-family: Georgia, 'Times New Roman', serif; font-size: 10.5pt; line-height: 1.45; color: #111; }
  h1 { font-size: 17pt; margin: 0.4em 0 0.6em; }
  h2 { font-size: 12pt; margin: 1.2em 0 0.4em; }
  table { border-collapse: collapse; width: 100%; margin: 0.6em 0; font-size: 9.5pt; }
  th, td { border: 1px solid #999; padding: 4px 6px; text-align: left; vertical-align: top; }
  th { background: #eee; }
  blockquote { margin: 0 0 1em; padding: 6px 10px; border: 1px dashed #b55; color: #833; font-size: 8.5pt; }
`;

const files = readdirSync(src, { recursive: true }).filter(f => f.endsWith('.md')).sort();
const browser = await chromium.launch();
const page = await browser.newPage();
for (const f of files) {
  const md = readFileSync(join(src, f), 'utf8');
  await page.setContent(`<!DOCTYPE html><html><head><meta charset="utf-8"><style>${css}</style></head><body>${marked.parse(md)}</body></html>`);
  const out = join(dst, f.replace(/\.md$/, '.pdf'));
  mkdirSync(dirname(out), { recursive: true });
  await page.pdf({ path: out, format: 'A4', margin: { top: '20mm', bottom: '20mm', left: '20mm', right: '20mm' },
    displayHeaderFooter: true, headerTemplate: '<span></span>',
    footerTemplate: '<div style="font-size:8px;width:100%;text-align:center;color:#666">Fictional sample – page <span class="pageNumber"></span> of <span class="totalPages"></span></div>' });
  console.log('PDF', relative(root, out));
}
await browser.close();
