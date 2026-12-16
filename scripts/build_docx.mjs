// Convert every contract in data/contracts/**.md to a Word file in data/contracts-docx/.
// Supports the Markdown the generator writes: headings, paragraphs, bold/italic,
// hard line breaks, a disclaimer blockquote, numbered lists and tables.
import { readdirSync, readFileSync, writeFileSync, mkdirSync } from 'node:fs';
import { join, dirname, relative } from 'node:path';
import { fileURLToPath } from 'node:url';
import { createRequire } from 'node:module';
import { marked } from 'marked';

const require = createRequire(import.meta.url);
const {
  Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell, WidthType,
  ShadingType, BorderStyle, AlignmentType, Footer, PageNumber, LevelFormat,
} = require('docx');

const root = join(dirname(fileURLToPath(import.meta.url)), '..');
const src = join(root, 'data', 'contracts');
const dst = join(root, 'data', 'contracts-docx');

const FONT = 'Georgia';
const PAGE_W = 11906, MARGIN = 1134;           // A4, 2 cm margins (DXA)
const CONTENT_W = PAGE_W - 2 * MARGIN;
const CELL_BORDER = { style: BorderStyle.SINGLE, size: 4, color: '999999' };

const decode = s => s.replace(/&quot;/g, '"').replace(/&#39;/g, "'").replace(/&amp;/g, '&')
  .replace(/&lt;/g, '<').replace(/&gt;/g, '>');

// Inline tokens -> TextRuns
function runs(tokens, fmt = {}) {
  const out = [];
  for (const t of tokens || []) {
    switch (t.type) {
      case 'strong': out.push(...runs(t.tokens, { ...fmt, bold: true })); break;
      case 'em': out.push(...runs(t.tokens, { ...fmt, italics: true })); break;
      case 'br': out.push(new TextRun({ break: 1 })); break;
      case 'link': out.push(...runs(t.tokens, fmt)); break;
      case 'codespan': out.push(new TextRun({ text: decode(t.text), ...fmt })); break;
      case 'text':
        if (t.tokens) out.push(...runs(t.tokens, fmt));
        else out.push(new TextRun({ text: decode(t.text), ...fmt }));
        break;
      default:
        if (t.raw) out.push(new TextRun({ text: decode(t.raw), ...fmt }));
    }
  }
  return out;
}

// Column widths: short columns (numbers, amounts) get just enough room to stay on
// one line; long text columns share the rest in proportion to their length.
function columnWidths(tok) {
  const rows = [tok.header, ...tok.rows];
  const text = (r, i) => (r[i]?.text || '').replace(/\*/g, '');
  const maxLen = tok.header.map((_, i) => Math.max(...rows.map(r => text(r, i).length)));
  const CHAR = 130;                                   // ~DXA per character at 9.5 pt
  let fixed = maxLen.map(l => (l <= 22 ? (l + 2) * CHAR : 0));
  const longTotal = maxLen.reduce((a, l, i) => a + (fixed[i] ? 0 : Math.min(l, 80)), 0);
  // Leave at least 35% of the width for text columns; if there are none, fill the page.
  const room = longTotal ? CONTENT_W * 0.65 : CONTENT_W;
  const fixedSum = fixed.reduce((a, b) => a + b, 0);
  if (fixedSum > room || !longTotal) fixed = fixed.map(f => Math.floor(f * room / fixedSum));
  const rest = CONTENT_W - fixed.reduce((a, b) => a + b, 0);
  const w = maxLen.map((l, i) => fixed[i] || Math.floor(rest * Math.min(l, 80) / longTotal));
  w[w.length - 1] += CONTENT_W - w.reduce((a, b) => a + b, 0);
  return w;
}

function table(tok) {
  const widths = columnWidths(tok);
  const row = (cells, header) => new TableRow({
    tableHeader: header,
    cantSplit: true,
    children: cells.map((c, i) => new TableCell({
      width: { size: widths[i], type: WidthType.DXA },
      borders: { top: CELL_BORDER, bottom: CELL_BORDER, left: CELL_BORDER, right: CELL_BORDER },
      shading: header ? { type: ShadingType.CLEAR, color: 'auto', fill: 'EEEEEE' } : undefined,
      margins: { top: 60, bottom: 60, left: 100, right: 100 },
      children: [new Paragraph({ spacing: { after: 0 }, children: runs(c.tokens, header ? { bold: true, size: 19 } : { size: 19 }) })],
    })),
  });
  return [
    new Table({ width: { size: CONTENT_W, type: WidthType.DXA }, columnWidths: widths,
      rows: [row(tok.header, true), ...tok.rows.map(r => row(r, false))] }),
    new Paragraph({ spacing: { after: 120 }, children: [] }),
  ];
}

function blocks(tokens, listRef) {
  const out = [];
  for (const t of tokens) {
    switch (t.type) {
      case 'heading':
        out.push(new Paragraph({ heading: t.depth === 1 ? 'Heading1' : 'Heading2', children: runs(t.tokens) }));
        break;
      case 'paragraph':
        out.push(new Paragraph({ children: runs(t.tokens) }));
        break;
      case 'blockquote':
        for (const p of t.tokens.filter(x => x.type === 'paragraph')) {
          out.push(new Paragraph({
            border: { top: { style: BorderStyle.DASHED, size: 6, color: 'BB5555', space: 4 },
                      bottom: { style: BorderStyle.DASHED, size: 6, color: 'BB5555', space: 4 },
                      left: { style: BorderStyle.DASHED, size: 6, color: 'BB5555', space: 4 },
                      right: { style: BorderStyle.DASHED, size: 6, color: 'BB5555', space: 4 } },
            spacing: { after: 240 },
            children: runs(p.tokens, { color: '883333', size: 17 }),
          }));
        }
        break;
      case 'list':
        for (const item of t.items) {
          const inline = item.tokens.flatMap(x => x.type === 'text' || x.type === 'paragraph' ? (x.tokens || [x]) : []);
          out.push(new Paragraph({
            numbering: t.ordered ? { reference: listRef, level: 0 } : { reference: 'bullets', level: 0 },
            children: runs(inline),
          }));
        }
        break;
      case 'table': out.push(...table(t)); break;
      case 'hr': case 'space': break;
      default: if (t.text) out.push(new Paragraph({ children: [new TextRun(decode(t.text))] }));
    }
  }
  return out;
}

const files = readdirSync(src, { recursive: true }).filter(f => f.endsWith('.md')).sort();
for (const f of files) {
  const md = readFileSync(join(src, f), 'utf8');
  const doc = new Document({
    creator: 'Renewal Assistant capstone (fictional sample data)',
    title: f,
    styles: {
      default: { document: { run: { font: FONT, size: 21 }, paragraph: { spacing: { after: 120, line: 288 } } } },
      paragraphStyles: [
        { id: 'Heading1', name: 'Heading 1', basedOn: 'Normal', next: 'Normal', quickFormat: true,
          run: { font: FONT, size: 34, bold: true }, paragraph: { spacing: { before: 120, after: 200 }, keepNext: true, outlineLevel: 0 } },
        { id: 'Heading2', name: 'Heading 2', basedOn: 'Normal', next: 'Normal', quickFormat: true,
          run: { font: FONT, size: 24, bold: true }, paragraph: { spacing: { before: 280, after: 100 }, keepNext: true, outlineLevel: 1 } },
      ],
    },
    numbering: { config: [
      { reference: 'numbered', levels: [{ level: 0, format: LevelFormat.DECIMAL, text: '%1.', alignment: AlignmentType.LEFT,
        style: { paragraph: { indent: { left: 567, hanging: 340 } } } }] },
      { reference: 'bullets', levels: [{ level: 0, format: LevelFormat.BULLET, text: '•', alignment: AlignmentType.LEFT,
        style: { paragraph: { indent: { left: 567, hanging: 340 } } } }] },
    ] },
    sections: [{
      properties: { page: { size: { width: PAGE_W, height: 16838 }, margin: { top: MARGIN, bottom: MARGIN, left: MARGIN, right: MARGIN } } },
      footers: { default: new Footer({ children: [new Paragraph({ alignment: AlignmentType.CENTER, children: [
        new TextRun({ text: 'Fictional sample – page ', size: 16, color: '666666' }),
        new TextRun({ children: [PageNumber.CURRENT], size: 16, color: '666666' }),
        new TextRun({ text: ' of ', size: 16, color: '666666' }),
        new TextRun({ children: [PageNumber.TOTAL_PAGES], size: 16, color: '666666' }),
      ] })] }) },
      children: blocks(marked.lexer(md), 'numbered'),
    }],
  });
  const out = join(dst, f.replace(/\.md$/, '.docx'));
  mkdirSync(dirname(out), { recursive: true });
  writeFileSync(out, await Packer.toBuffer(doc));
  console.log('DOCX', relative(root, out));
}
