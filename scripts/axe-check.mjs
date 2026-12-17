// axe-check.mjs — axe-core real sobre docs/index.html (jsdom).
// Ferramentas pinadas em tools-axe/ (npm ci --prefix tools-axe).
// color-contrast desligado no jsdom (sem layout); contraste é conferido
// nos tokens/DESIGN.md e no screenshot olhado. Critical/serious reprova.
import { readFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { join } from 'node:path';
const require = createRequire(join(process.cwd(), 'tools-axe', 'package.json'));
const { JSDOM } = require('jsdom');
const axe = require('axe-core');
const html = readFileSync('docs/index.html', 'utf8');
const dom = new JSDOM(html, { url: 'https://exemplo.local/' });
const resultado = await axe.run(dom.window.document.documentElement, {
  rules: { 'color-contrast': { enabled: false } },
});
const graves = resultado.violations.filter(
  (v) => ['critical', 'serious'].includes(v.impact));
if (graves.length) {
  console.error('axe: violações critical/serious:', graves.map((v) => v.id).join(', '));
  process.exit(1);
}
console.log('axe: 0 violações critical/serious;', resultado.violations.length, 'menores registradas');
