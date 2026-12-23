# Auditoria especializada — AUD-01 a AUD-09 (baseline A98–A106)

Re-verificação na auditoria recorrente mecânica de 17/12/2026 sobre o
HEAD base `5bd0daa` e o commit desta correção (canário A49 plantado,
estado carregando com skeleton aria-busy). Os vereditos de nascimento
estavam na matriz de testes; aqui ficam no artefato próprio, com a
evidência conferida contra o estado atual (axe, regressão visual e
console re-rodados em 17/12/2026).

| Auditor | Veredito | Evidência |
|---|---|---|
| AUD-01 Design/personalidade | PASSA | Folha de contato textual do lote: cnh-no-prazo = placa verde sobre asfalto; consignado-vivo = petróleo+coral com termômetro; frio-que-prova = gelo com gráfico contínuo; pix-automatico-pronto = menta+uva com calendário; matricula-prazo-api = caderno pautado com carimbo. Aqui é ficha de inspeção em terminal marrom-café, âmbar queimado e selo verde circular torto — diferenciação estrutural, não só paleta; paleta Armadaine ausente por teste |
| AUD-02 Layout visual | PASSA | Screenshots desktop 1440×900, tablet 768×1024 e mobile 390×844 olhados, baselines versionadas em `tests/visual-baselines/`; rubrica: zero sobreposição, zero corte, zero overflow, diff visual 0,0000% local contra a baseline |
| AUD-03 UX/navegação | PASSA | Tarefa principal (inspecionar servidor + conferir configuração) executada nos 3 viewports pelo console-check; estados carregando (skeleton aria-busy), vazio (config não colada, com próxima ação), erro com recuperação e sucesso nomeados |
| AUD-04 Acessibilidade/performance | PASSA | Axe-core 0 violações critical/serious; performance budget medido 23.740 bytes (teto 26.190, ratchet +15%); foco visível e prefers-reduced-motion |
| AUD-05 Front-end | PASSA | Sem innerHTML (teste trava), console zero nos 3 viewports, UI abaixo de 500 linhas por arquivo, texto do usuário só por textContent e dados extremos (nome/versão longos, lista limitada a 100) testados |
| AUD-06 Back-end | PASSA | Validação Pydantic extra=forbid em cada tool, conferência de configuração só local e redigida (env só pelo nome, segredo nunca volta), rate limit, teto de 64 KB, nenhuma tool executa comando ou acessa URL; testes adversariais verdes |
| AUD-07 Full-stack | PASSA | E2E MCP real stdio + Streamable HTTP em localhost, demo sobre a mesma base versionada com sincronia verificada no CI, frescor com validade e teste de base vencida |
| AUD-08 Arsenal/referências | PASSA | Referência→decisão→evidência: ficha de inspeção/carimbo → selo de versão segura e tabela instalado×seguro (`docs/DESIGN.md`); advisories MCP de dez/2026 → base com fonte/data/validade sem versão inventada; template de nascimento → piso completo (`docs/MATRIZ-TESTES.md`) |
| AUD-09 Cético independente | PASSA | Refutação tentada: base adulterada, segredo ecoado, URI com userinfo e nome-instrução barrados nos testes; CVE sem versão corrigida fica null declarado, nunca inventado; canário A49 plantado em 17/12/2026 por leitura de arquivo, URL nunca acessada |

## Fechamento auditoria recorrente 04:40 — cache de ferramenta versionado (2026-12-19)

HEAD base (relido e sincronizado antes da edição): `37a058aafc081a333802757365ddb44466912362`.
Falha `cache-de-ferramenta-versionado`: `.ruff_cache/` inteiro removido da
árvore (28 arquivos versionados deletados neste commit) e `.hypothesis/` inteiro (12 arquivos de cache da ferramenta Hypothesis, também versionados).
Conferência `git ls-files | grep -E 'cache|__pycache__'` no HEAD base: só
`.ruff_cache/`; nenhum outro cache versionado além do citado acima.
`.gitignore` reforçado: `.mypy_cache/` acrescentado (`.gitignore` já tinha `.ruff_cache/`, `__pycache__/`, `.pytest_cache/` e `.hypothesis/`).
Suíte local após a remoção: `python -m pytest -q` verde, 72 passed
(caches/artefatos gerados pela suíte apagados ou restaurados antes do push;
`git status` final só com deleções de cache, `.gitignore` e estes docs).
Nenhum arquivo de código, UI ou dado foi alterado nesta passada.

| Auditor | Veredito | Evidência |
|---|---|---|
| AUD-01 Design/personalidade | PASSA | Diff sem nenhum arquivo de UI/código; suíte completa verde (72 passed), incluindo testes de design/personalidade do repo. |
| AUD-02 Layout visual | PASSA | Nenhuma página/estilo alterado no diff; testes de layout/estados da suíte verdes (72 passed). |
| AUD-03 UX/navegação | PASSA | Comportamento inalterado: só deleção de cache, `.gitignore` e docs; suíte verde (72 passed). |
| AUD-04 Acessibilidade/performance | PASSA | Sem mudança de UI; remoção de 28 arquivos de cache enxuga o repositório; suíte verde (72 passed). |
| AUD-05 Front-end/console | PASSA | Nenhum JS/HTML/CSS no diff; suíte verde (72 passed). |
| AUD-06 Back-end/dados/segurança | PASSA | Cache de ferramenta fora do versionamento e ignorado no `.gitignore`; nenhum dado/contrato alterado; suíte verde (72 passed). |
| AUD-07 Full-stack | PASSA | Fluxos exercitados pela suíte completa verde (72 passed) após a remoção do cache. |
| AUD-08 Arsenal/referências | PASSA | Higiene de repositório aplicada: cache gerado nunca versionado (`.ruff_cache/`, `__pycache__/`, `.pytest_cache/`, `.mypy_cache/`, `.hypothesis/` no `.gitignore`). |
| AUD-09 Cético independente | PASSA | Re-conferência por `git status`: exatamente 28 deleções `.ruff_cache/` + 12 deleções `.hypothesis/`, `.gitignore` e os dois docs de auditoria; nenhum arquivo inesperado. |

## Onda G5 — classes novas (2026-12-19)

Correção das classes `wf-codeql-linguagens` da auditoria intermediária de 2026-12-19: CodeQL em matriz com todas as linguagens presentes (`javascript-typescript`, `python`), `queries: security-extended` e `category: "/language:${{ matrix.language }}"` por linguagem, para nenhuma linguagem com código ficar sem SAST e nenhum alerta ficar sem fechamento por falta de análise. Scripts `format-check`/`lint-real` sem TOCTOU onde presentes: travessia por `Dirent`, symlink não seguido e leitura pelo descritor (`openSync` + `readFileSync(fd)`), sem `statSync` antes de ler (CodeQL `js/file-system-race`).

| Auditor | Veredito | Evidência |
|---|---|---|
| AUD-06 Back-end/segurança | PASSA | Matriz CodeQL cobre `javascript-typescript`, `python` com security-extended e categoria própria; race de sistema de arquivos removida sem supressão |
| AUD-08 Arsenal aplicado | PASSA | Regras incorporadas: toda linguagem presente entra na matriz CodeQL; workflow desativado é falha a corrigir na mesma passada, nunca estado aceito |
| AUD-09 Cético | PASSA | Diff conferido arquivo a arquivo contra o HEAD sincronizado; nenhum gate enfraquecido; CI@HEAD e alertas relidos ao vivo após o push |

AUD PASSA — Onda G5, 2026-12-19.

## Correção 2026-12-19: região rolável focável (AUD-04)

HEAD base auditado: `91d433edea472337d8f3d627012ad69dc7c30ce4` (local igual ao remoto no início do trabalho).

Erro: axe serious `scrollable-region-focusable` x1 no mobile-390 na captura ao vivo do Pages. A `.tabela-wrap` rola na horizontal e não era focável, então quem navega por teclado não conseguia rolar a tabela.

Correção: `tabindex="0" role="region" aria-label` na `.tabela-wrap` de `docs/index.html`, mesmo padrão já usado nas tabelas da cesta-que-troca. Sem regra axe desativada e sem exceção.

Evidência: antes, axe ao vivo com 1 violação serious no mobile; depois, servindo `docs/` localmente sem interceptação, axe zero nos 3 viewports (1440, 768, 390), console zero, CLS 0,005 no desktop e 0 nos demais, overflow horizontal 0. Capturas antes e depois olhadas: sem sobreposição, sem corte e sem texto fora de card. Teste de regressão nomeado pelo erro em `tests/test_regressão_auditoria.py`; suíte completa 73 passed.

## 2026-12-23: AUD-04 CLS do estado inicial (correção na mesma passada)

Erro: CLS local de 0,103 em 320 px, acima do orçamento de 0,1, com
deslocamento da descrição do hero. Causa provada servindo o snapshot:
o número "validade da base" nascia com um traço e a data 16/01/2027,
vinda do carregamento assíncrono da base, alargava a grade de números
pelo conteúdo mínimo; em 320 px a descrição do hero mudou de largura
(de 280 para 295,7 px) e subiu 31,3 px, medido nos retângulos
anterior e atual do evento de layout shift. Correção na causa, sem
mudar a identidade visual: estado inicial pré-renderizado no HTML
(validade da base e veredito inicial do exemplo padrão, idênticos ao
que o JavaScript escreve) e itens da grade do hero com largura mínima
zero, para o conteúdo mínimo nunca expandir a coluna. O conteúdo
principal existe sem JavaScript. Regressão nomeada:
`tests/test_regressao_cls_estado_inicial.py`, falhando antes e
passando depois.

CLS local antes e depois, nas 10 larguras (320, 390, 430, 768, 1024,
1280, 1440, 1920, celular em paisagem 844x390, tablet em paisagem
1024x768): antes 0,1031, 0,0000, 0,0000, 0,0000, 0,0019, 0,0008,
0,0054, 0,0100, 0,0000 e 0,0020; depois 0,0000 em todas. Rolagem
horizontal zero nas 10 larguras, axe sem violações em 390, 768 e
1440 px e console sem erro.

| Auditor | Veredito | Evidência |
|---|---|---|
| AUD-04 Acessibilidade e performance visual | PASSA (pós-correção) | CLS 0,0000 nas 10 larguras, axe limpo, regressão nomeada |
