# mcp-versao-segura — Qual versão de servidor MCP já está corrigida?

Servidor [MCP](https://modelcontextprotocol.io) local e gratuito que responde, **antes de instalar**, qual versão de servidor MCP já está corrigida — com severidade, tipo de falha em linguagem simples, fonte, data e validade da base. Também confere em lote a configuração do seu agente (instalado × seguro), só localmente e com segredos redigidos.

**Demo:** https://manoelvictord.github.io/mcp-versao-segura/

## Captura de tela

![Captura de tela da interface do projeto](tests/visual-baselines/desktop.png)

## A dor

Dezembro de 2026 foi o mês do MCP: a **v2.7.0 do projeto MCP (05/12/2026) corrigiu 32 advisories** — 5 críticos, todos no **mcp-server-git**, incluindo execução de comando via configuração do repositório — e a **v2.8.0 (11/12/2026)** completou correções que a anterior deixou abertas. Advisory de 03/12/2026 (CVE-2026-143959) mostrou servidor entregando a chave de API do operador a quem chamasse o endpoint com header controlado pelo atacante. Mesmo assim, o agente instala ou atualiza servidor MCP sem saber qual versão é segura — e servidor MCP comprometido roda com as credenciais do desenvolvedor: é a máquina inteira, não um bug isolado.

## A invariante

> **A base só afirma o que a fonte registra. Servidor fora da base não é servidor seguro, e versão corrigida que a fonte não informa nunca é inventada.**

`CVE-2026-143959` e `MAL-2026-21794` (pacote MCP malicioso sinalizado em 15/12/2026) ficam sem versão corrigida nesta base porque a fonte não a informa — e `validar_snapshot` reprova base que invente. A base tem **validade** (2027-01-16): vencida, as respostas declaram `base_vencida` e o workflow de frescor reprova até a re-cura nas fontes.

## Ferramentas (6)

| Tool | O que responde |
|---|---|
| `versao_segura_consultar(nome)` | Versão corrigida e recomendada, severidade, falha em linguagem simples, fonte/data |
| `versao_segura_conferir_instalado(nome, versao_instalada)` | Instalado × seguro: vulnerável, corrigida mas atualizar, ou selo de versão segura |
| `versao_segura_conferir_config(config_json)` | Lote da configuração do agente (`mcpServers`), só local e redigida |
| `versao_segura_listar()` | Servidores e releases da base versionada |
| `versao_segura_advisories(severidade?)` | Advisories registrados, sem versão inventada |
| `versao_segura_base_info()` | Versão, validade, totais e a invariante da base |

Exemplo: `mcp-server-git` na 2.6.0 → **vulnerável** (abaixo da corrigida 2.7.0); na 2.7.0 → **corrigida, mas atualizar** para 2.8.0; na 2.8.0 → **✓ versão segura**.

## Uso

```bash
pip install -e .
mcp-versao-segura                    # stdio (padrão)
python -m mcp_versao_segura --transport streamable-http --port 8000   # só localhost
```

Configuração típica de cliente MCP:

```json
{
  "mcpServers": {
    "mcp-versao-segura": { "command": "python", "args": ["-m", "mcp_versao_segura"] }
  }
}
```

## Base versionada

`data/snapshot.json` (versão `2026.12.17`, válida até `2027-01-16`) é a única fonte; a demo do Pages serve a mesma base (`docs/data/snapshot.json`, sincronia verificada no CI). Fonte primária: releases oficiais v2.7.0 e v2.8.0 do projeto MCP (modelcontextprotocol/servers), conferidas em 17/12/2026 — URLs em `fonte_url`/`releases[].url` da base e em cada resposta (`fonte_tipo: primaria`). `CVE-2026-143959` e `MAL-2026-21794` seguem só do registro de 15/12/2026, sem servidor/versão nomeados. A base também viaja dentro do pacote instalado (package-data `mcp_versao_segura/data/snapshot.json`, sincronizada com `data/` no CI), e pré-release (ex.: `2.8.0-beta.1`) nunca recebe selo de versão segura. Nenhum advisory, servidor ou versão além do registrado foi inventado. Para atualizar: edite a base só com fato de fonte verificável, rode `scripts/update_snapshot.py`, `scripts/check_data.py`, `scripts/check_frescor.py` e `scripts/sync_demo_data.py`.

## Segurança (baseline)

- **M1** validação Pydantic em cada tool, `extra="forbid"` — nome/versão com formato fechado, configuração com teto de 64 KB; nenhuma tool aceita comando para executar nem URL para acessar.
- **M2** rate limit por tool (120/min). **M3** teto de resposta. **M4** saída marcada como dado e sanitizada contra prompt injection.
- **Conferência de configuração só local e redigida:** nenhum comando é executado, nenhuma URL é acessada, valor de variável de ambiente nunca volta (só o nome da chave), argumento com cara de segredo é redigido e URL aparece só pelo host.
- Sem rede, sem shell, sem persistência. HTTP/SSE só em loopback, com trava fail-closed também em `server.run()` (exposição exige proxy autenticado — ver arquitetura).
- CI bloqueante: testes com coverage e threshold (inclui E2E MCP real stdio + Streamable HTTP), ruff, Bandit, Gitleaks, TruffleHog, pip-audit, CodeQL, Semgrep, Trivy, SBOM, Zizmor, gate visual (console silencioso + axe + regressão nos 3 viewports + performance budget), ZAP, Scorecard, Socket, fuzz e mutação agendados, frescor da base e trava do canário A49.
- Matriz de testes por camada: [docs/MATRIZ-TESTES.md](docs/MATRIZ-TESTES.md). Arquitetura: [docs/architecture.md](docs/architecture.md). Design: [docs/DESIGN.md](docs/DESIGN.md). Modelo de ameaças: [THREAT-MODEL.md](THREAT-MODEL.md). Resposta a incidente: [INCIDENT-RESPONSE.md](INCIDENT-RESPONSE.md).

- **Canary token (A49) plantado em 17/12/2026:** https://bpdta9rbfnb2a27bcpdmakkr0.canarytokens.com/ —
  tripwire de detecção (web bug, memo conforme o repositório); se
  alguém acessar, o alerta chega ao e-mail do mantenedor. Nunca
  acessada por nós; a trava `canary-trava` confere a presença aqui e
  no THREAT-MODEL sem acessar a URL.

## Limites honestos

- A base cobre o que a fonte de 15/12/2026 registra (projeto MCP, mcp-server-git e dois advisories sem servidor nomeado). Não é um banco completo de advisories: ausência na base nunca é garantia, e a conferência não substitui os advisories oficiais de cada servidor.
- A versão conferida é a fixada na configuração (`pacote@x.y.z`, `pacote==x.y.z`); servidor sem versão fixada é declarado como não identificado, nunca presumido seguro.

MIT © Manoel Victor Duarte
