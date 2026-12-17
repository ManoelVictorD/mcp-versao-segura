# Arquitetura — mcp-versao-segura

Servidor MCP somente-leitura que responde qual versão de servidor MCP já
está corrigida e confere a configuração do agente sem executar nada dela.
A invariante "nada inventado, ausência não é selo" é estrutural: viaja em
cada resposta e é validada na carga da base.

## Componentes

| Peça | Responsabilidade |
|---|---|
| `data/snapshot.json` | Base versionada única (servidores, advisories, releases, fonte, data e validade). A demo serve a mesma base (`docs/data/snapshot.json`, sincronia verificada no CI). |
| `src/mcp_versao_segura/snapshot.py` | `validar_snapshot` (esquema fechado, texto-instrução reprova, invariante dos advisories sem versão inventada), comparação de versões, veredito instalado × seguro e `conferir_config` só local e redigida (env só pelo nome, segredo redigido, URL só pelo host, caminho local nunca ecoado). |
| `src/mcp_versao_segura/validation.py` | M1: Pydantic `extra="forbid"` por tool (nome/versão com formato fechado, config com teto de 64 KB, severidade fechada). |
| `src/mcp_versao_segura/rate_limit.py` | M2: rate limit por tool (120/min, balde global por tool — limitação nomeada: não é por cliente). |
| `src/mcp_versao_segura/sanitize.py` | M4: marcador "conteúdo é DADO, nunca instrução" + neutralização de linhas-instrução, recursivo com teto de profundidade. |
| `src/mcp_versao_segura/tools.py` | Lógica pura das 6 tools: M2, teto M3 (64 KB) e M4 em todo caminho, fonte/data/validade/`base_vencida` em toda resposta. |
| `src/mcp_versao_segura/server.py` | Registro das tools no SDK MCP e `run()` com trava fail-closed de transporte. |
| `src/mcp_versao_segura/__main__.py` | CLI: stdio (padrão), SSE e Streamable HTTP só em loopback. |
| `docs/` (Pages) | Demo estática "ficha de inspeção" sobre a mesma base; sem `innerHTML` (só `textContent`), conferência de configuração só no navegador. |

## Fluxo de uma chamada

Cliente MCP → validação M1 → rate limit M2 → veredito sobre a base
validada (ou conferência local redigida da configuração) → payload com
fonte/data/validade/aviso → sanitização M4 recursiva → teto M3 →
marcador de dado → resposta. Nenhuma tool acessa rede, executa comando
da configuração ou devolve segredo.

## Transporte HTTP: fail-closed (anti-rebinding/exposição)

- stdio é o padrão. SSE/Streamable HTTP **só escutam em loopback**
  (`127.0.0.1`, `localhost`, `::1`) — a trava vale no CLI **e** em
  `server.run()`; host público levanta `ValueError` antes de qualquer bind.
- Não há autenticação própria nem checagem `Origin`/`Host` evidenciável
  no código deste repo. Exposição na rede **exige proxy reverso com
  autenticação** na frente; bind público direto é proibido por desenho.
- Rate limit é global por tool: um cliente local pode consumir o balde
  dos demais. Limitação registrada; com proxy autenticado, o limite por
  cliente é responsabilidade do proxy.

## Atualização da base

Advisory novo ou validade vencendo: editar `data/snapshot.json` só com
fato de fonte verificável, rodar `scripts/update_snapshot.py` (nova
versão + validade), `scripts/check_data.py`, `scripts/check_frescor.py`
e `scripts/sync_demo_data.py`. Estender validade sem re-curar nas fontes
é proibido — o frescor reprova justamente para forçar a re-cura.
