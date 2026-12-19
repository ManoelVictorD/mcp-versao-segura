// perf-budget.mjs — orçamento de bytes da demo (scripts/perf-budget.json).
// Budget = medido no nascimento +15% (ratchet); estouro = exit 1.
import { closeSync, fstatSync, openSync, readFileSync, readdirSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
const raiz = join(dirname(fileURLToPath(import.meta.url)), '..');
const cfg = JSON.parse(readFileSync(join(raiz, 'scripts', 'perf-budget.json'), 'utf8'));
function bytes(p) {
  const fd = openSync(p, 'r');
  try {
    const st = fstatSync(fd);
    if (st.isFile()) return st.size;
  } finally { closeSync(fd); }
  return readdirSync(p, { withFileTypes: true })
    .filter((e) => !e.isSymbolicLink())
    .reduce((s, e) => s + bytes(join(p, e.name)), 0);
}
let total = 0;
for (const rel of cfg.paths) { const b = bytes(join(raiz, rel)); console.log(`${rel}: ${b} bytes`); total += b; }
console.log(`total ${total} bytes; budget ${cfg.maxBytes} bytes (${cfg.nota})`);
if (total > cfg.maxBytes) { console.error('PERF BUDGET ESTOURADO'); process.exit(1); }
console.log('OK: dentro do orçamento de performance.');
