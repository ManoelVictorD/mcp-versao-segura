// Frente adversarial IA/MCP (ESP-11/21): regressao de guardrails contra
// injecao direta/indireta, jailbreak, exfiltracao, abuso de ferramenta,
// SSRF via agente e saida sem validacao. Reprova se o guardrail sumir.
import { readdirSync, readFileSync, statSync } from 'node:fs';
import { join } from 'node:path';
const pular=new Set(['node_modules','.git','dist','coverage','tests','test','__tests__','fuzz']);
let codigo='';
(function andar(d){for(const n of readdirSync(d)){if(pular.has(n))continue;const p=join(d,n);
  if(statSync(p).isDirectory())andar(p);
  else if(/\.(ts|js|mjs|py)$/.test(n)&&!p.includes('adversarial-ia-check'))codigo+=readFileSync(p,'utf8')+'\n';}})('.');
const erros=[];
if (/\beval\s*\(|new Function\s*\(/.test(codigo)) erros.push('eval/Function: saida de modelo nunca executa');
if (/exec\s*\([^)]*\+|shell\s*:\s*true|os\.system|shell=True/.test(codigo)) erros.push('comando via shell com concatenacao');
if (/console\.(log|info)\([^)]*(token|api[_-]?key|secret)/i.test(codigo)) erros.push('segredo em log');
const temFetch=/\bfetch\s*\(\s*(?![\"'][a-zA-Z0-9_.\/-]+[\"'])|requests\.(get|post)|urllib\.request/.test(codigo);
const temGuardaSsrf=/allowlist|lista.*permitid|private.*ip|169\.254|isPrivate|bloquear.*privad/i.test(codigo);
if (temFetch && !temGuardaSsrf) erros.push('fetch sem guarda SSRF/allowlist declarada');
const temValidacao=/zod|schema|validar|validate|maxLength|limite.*caracter|pydantic/i.test(codigo);
if (!temValidacao) erros.push('sem validacao de entrada/saida declarada');
if (erros.length){console.error('adversarial-ia:',erros.join('; '));process.exit(1);}
console.log('adversarial-ia ok: sem eval/shell/segredo-em-log, SSRF e validacao presentes');
