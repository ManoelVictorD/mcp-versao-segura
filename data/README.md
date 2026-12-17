# Base de dados — mcp-versao-segura

- `snapshot.json` — base versionada única (versão `2026.12.17`, válida
  até `2027-01-16`): servidores com versão corrigida/recomendada,
  severidade e tipo de falha em linguagem simples; advisories
  registrados; releases do projeto MCP. Fonte e data no próprio arquivo.
- `snapshot.meta.json` — metadados da versão (totais, validade, fontes,
  invariante, diff).
- A demo do Pages serve cópia idêntica em `docs/data/snapshot.json` e o
  pacote instalado carrega `src/mcp_versao_segura/data/snapshot.json`
  (package-data); as três cópias são conferidas idênticas por
  `scripts/sync_demo_data.py --check` no CI.
- Fonte primária das releases: URLs oficiais v2.7.0/v2.8.0 do projeto
  MCP em `fonte_url` e `releases[].url` (`fonte_tipo: primaria` exige
  URL https em `validar_snapshot`); os dois advisories sem servidor
  nomeado seguem só do registro de 15/12/2026, declarados.

## Invariante

A base **só afirma o que a fonte registra**: servidor, advisory ou
versão que a fonte não informa fica `null` e declarado — nunca
inventado. `CVE-2026-143959` e `MAL-2026-21794` não têm versão
corrigida nesta base porque a fonte não a informa; `validar_snapshot`
reprova base que invente. Vencida a validade, `scripts/check_frescor.py`
reprova e as respostas declaram `base_vencida` até a re-cura nas fontes.
