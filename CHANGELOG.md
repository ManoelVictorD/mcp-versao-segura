# Changelog — mcp-versao-segura

## Fechamento da quíntupla — 2026-12-17

- mypy real no CI (antes só a config), permissões do Pages no job, CSP da demo com `base-uri 'none'`, rate limit global por tool documentado no THREAT-MODEL e E2E preservando PYTHONPATH.
- `docs/ESPECIALISTAS.md` ESP-01–21 e `docs/ARSENAL-2026-12-17.md`.

## 1.0.2 — 2026-12-17

- Correção da auditoria quíntupla (passadas 3/4): pré-release nunca é tratada como release segura (semver completo, teste que consagrava o bug corrigido); redação de configuração não ecoa JWT/base64, segredo curto após flag nem caminho local POSIX/Windows; base incluída no pacote instalado via package-data + MANIFEST.in, com sincronia das três cópias no CI; fonte primária oficial das releases v2.7.0/v2.8.0 com URL em cada resposta (advisories sem servidor nomeado declarados como registro secundário).

## 1.0.1 — 2026-12-17

- Canário A49 plantado (README + THREAT-MODEL, URL nunca acessada); estado carregando com skeleton aria-busy; auditoria especializada AUD-01–09 em artefato próprio `docs/AUDITORIA-ESPECIALIZADA.md`.

## 1.0.0 — 2026-12-17

- Nascimento no lote GitHub 17/12/2026 (MCP, painel row 3809, aprovado pelo Manoel em 15/12/2026 às 12:06).
- Base versionada `2026.12.17` (válida até 2027-01-16), só a partir da análise aprovada: projeto MCP v2.7.0 (05/12/2026) corrigiu 32 advisories, 5 críticos no mcp-server-git (execução de comando via configuração do repositório); v2.8.0 (11/12/2026) completou correções e é a recomendada. `CVE-2026-143959` e `MAL-2026-21794` registrados sem versão corrigida inventada.
- 6 tools MCP (stdio, SSE e Streamable HTTP em localhost): consultar, conferir instalado × seguro, conferir configuração do agente em lote (só local e redigida), listar, advisories e info da base — fonte, data e validade em cada resposta.
- Demo no GitHub Pages com identidade própria (ficha de inspeção em terminal marrom-café, âmbar queimado e selo verde) sobre a mesma base, com tabela instalado × seguro e conferência de configuração no navegador.
- Nascimento com o piso completo: coverage com threshold, mutação dirigida com break 100% agendada, axe, regressão visual nos 3 viewports, performance budget, frescor da base com validade, sem `innerHTML`, tokens + DESIGN.md, estados e dados extremos, gate visual + axe + console zero.
- Ressalva nomeada: canário A49 não plantado — geração sem browser retornou 405 em 17/12/2026; nenhuma URL inventada ou acessada; trava `canary-trava` vermelha honesta até o plantio (ver README/THREAT-MODEL).
