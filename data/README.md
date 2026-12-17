# Base de dados — mcp-versao-segura

- `snapshot.json` — base versionada única (versão `2026.12.17`, válida
  até `2027-01-16`): servidores com versão corrigida/recomendada,
  severidade e tipo de falha em linguagem simples; advisories
  registrados; releases do projeto MCP. Fonte e data no próprio arquivo.
- `snapshot.meta.json` — metadados da versão (totais, validade, fontes,
  invariante, diff).
- A demo do Pages serve cópia idêntica em `docs/data/snapshot.json`
  (`scripts/sync_demo_data.py`, conferido no CI).

## Invariante

A base **só afirma o que a fonte registra**: servidor, advisory ou
versão que a fonte não informa fica `null` e declarado — nunca
inventado. `CVE-2026-143959` e `MAL-2026-21794` não têm versão
corrigida nesta base porque a fonte não a informa; `validar_snapshot`
reprova base que invente. Vencida a validade, `scripts/check_frescor.py`
reprova e as respostas declaram `base_vencida` até a re-cura nas fontes.
