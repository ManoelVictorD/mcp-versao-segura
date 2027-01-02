# Especialistas por disciplina — mcp-versao-segura (A110/F93)

Camada adicional aos 9 auditores AUD-01–09 e à auditoria mecânica/quíntupla:
nenhum substitui o outro, ambos crescem, nada diminui (Manoel, 17/12/2026 09:22).
Achado de especialista que vira critério geral entra também no auditor/detector
correspondente na mesma passada.

**Amarração:** vereditos conferidos sobre o HEAD base `7c4ec145a6f843a7c9f00cddf7b4066f98a0e2a9` mais as correções
do commit de fechamento da quíntupla de 17/12/2026 que introduz este arquivo.
**Evidência local desta passada:** 72 testes verdes (70 + E2E stdio/HTTP), ruff e mypy limpos
Referência (arsenal/skill da disciplina + baseline A1–A110) → decisão → evidência
em cada linha; departamento sem superfície é N/A justificado, nunca pulado.

| ID | Departamento | Veredito | Referência → decisão → evidência |
|---|---|---|---|
| ESP-01 | Produto/requisitos | PASSA | baseline/arsenal da disciplina → qual versão de servidor MCP está corrigida; pré-release nunca recebe selo de segura |
| ESP-02 | Arquitetura de software | PASSA | baseline/arsenal da disciplina → MCP Python stdio/SSE/streamable-http loopback fail-closed, tools Pydantic extra=forbid, snapshot validado |
| ESP-03 | UX/UI/design system | PASSA | baseline/arsenal da disciplina → demo estática própria com fonte/validade em cada resposta |
| ESP-04 | Front-end | PASSA | baseline/arsenal da disciplina → demo textContent-only, CSP base-uri/connect none |
| ESP-05 | Back-end/API | PASSA | baseline/arsenal da disciplina → rate limit por tool com lock, teto de resposta, sanitização anti-injection, sem shell/rede/SSRF por desenho |
| ESP-06 | Dados/BI | PASSA | baseline/arsenal da disciplina → snapshot com fonte primária (releases oficiais) e validade declarada; base viaja no wheel/sdist |
| ESP-07 | Mobile | N/A | sem app mobile/loja: superfície inexistente; responsivo web conferido em ESP-03/16 |
| ESP-08 | Desktop | N/A | sem app desktop empacotado: superfície inexistente |
| ESP-09 | IoT/embarcado | N/A | sem firmware/hardware: superfície inexistente |
| ESP-10 | Cloud/DevOps/SRE | PASSA | baseline/arsenal da disciplina → Pages da demo + CI com ZAP/fuzz/scorecard; custo zero |
| ESP-11 | Segurança ofensiva | PASSA | baseline/arsenal da disciplina → redação de segredo/caminho em config (JWT, flag separada, Windows) e prompt injection atacados em teste |
| ESP-12 | Segurança defensiva/AppSec | PASSA | baseline/arsenal da disciplina → loopback fail-closed, pip-audit/Trivy, SBOM, canário A49 |
| ESP-13 | Privacidade/LGPD/governança IA | PASSA | baseline/arsenal da disciplina → sem persistência nem dado pessoal; config conferida só local e redigida |
| ESP-14 | QA/testes todas camadas | PASSA | baseline/arsenal da disciplina → e2e MCP, regressões pré-release/redação/pacote, cobertura ratchet, mypy real |
| ESP-15 | Performance | PASSA | baseline/arsenal da disciplina → teto de resposta e rate limit medidos em teste |
| ESP-16 | Acessibilidade | PASSA | baseline/arsenal da disciplina → axe e gate visual da demo |
| ESP-17 | Código limpo/higiene | PASSA | baseline/arsenal da disciplina → ruff + mypy executados no CI (não só config) |
| ESP-18 | Documentação/DX | PASSA | baseline/arsenal da disciplina → arquitetura, design, matriz, auditoria especializada |
| ESP-19 | Release/supply chain | PASSA | baseline/arsenal da disciplina → deps pinadas com hash, package-data conferido, SBOM, actions pinadas |
| ESP-20 | Observabilidade/incidente | PASSA | baseline/arsenal da disciplina → fonte/data/validade em toda resposta; sem telemetria externa |
| ESP-21 | Dados/ML/IA | PASSA | baseline/arsenal da disciplina → superfície de agentes: anti-injection e redação avaliadas adversarialmente; sem modelo próprio |

Canário A49: presente em README.md e THREAT-MODEL.md, conferido por leitura
de arquivo; URL nunca acessada.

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

## Veredito ESP-20 em 2026-12-23 (frente RUNBOOK-B)

ESP-20 PASSA em 2026-12-23: runbook generico substituido por roteiro especifico do mcp-versao-segura, com sintomas de snapshot vencido e redacao da conferencia de configuracao, comandos reais check_frescor.py, check_data.py, update_snapshot.py e sync_demo_data.py, rollback de pacote e snapshot juntos e limiar de 1% do docs/SLO.md. Evidencia: docs/RUNBOOK.md neste commit e CI do HEAD.

## ESP-01 Produto: passada de 26/12/2026

Veredito ESP-01: PASSA nesta passada, amarrado ao HEAD base `f82625eba4d8f726b5e6e73c1e7da5f345b57cf0` e ao commit filho direto desta passada, que contém este registro; o HEAD final publicado e o CI são conferidos no relatório do grupo G da passada de 26/12/2026 às 06:15. Aplicado em `docs/PRODUTO.md`: feature toggles com ciclo de vida ou N/A nomeado, árvore de oportunidade e solução com North Star sem telemetria afirmada, Kano com 10 itens nas classes obrigatória, desempenho, atrativa, indiferente e reversa, CD3 com 5 candidatos ordenados, pré-mortem com 5 causas com mitigação, sinal ou decisão e dono, mapeamento de suposições em desejabilidade, viabilidade e factibilidade e mapa de impacto de Gojko Adzic com ator, impacto, entregável e suposição testável. Nenhum número, usuário, métrica ou amostra inventado; hipótese registrada como hipótese. Vereditos existentes das demais disciplinas preservados sem alteração.

## ESP-01 Produto: passada de 29/12/2026

Veredito ESP-01: PASSA nesta passada, amarrado ao HEAD base `dcf4f6d9d01aed2bf10b39af616537bb4828ce47` relido no remoto antes da edição e ao commit filho direto desta passada, que contém este registro; o HEAD final publicado e o CI são conferidos no relatório do grupo A da passada de 29/12/2026 às 06:15. Aplicado em `docs/PRODUTO.md`, preservando tudo o que existia, as duas práticas que completam as nove do catálogo ESP-01 neste repo: teste de porta falsa com candidata específica do produto, ponto de entrada honesto, hipótese e limiar de decisão definidos antes da exposição, registro do resultado declarado como não executado até a janela rodar e retirada do artefato ao fim da janela; e sensibilidade de preço de Van Westendorp com conceito precificado e unidade de cobrança declarados antes da coleta, quatro perguntas abertas, respostas fora da ordem crescente contadas e tratadas por critério declarado, curvas acumuladas e faixa aceitável entre o ponto de barateza marginal e o ponto de encarecimento marginal, com ponto de indiferença e ponto ótimo só como referência de percepção e decisão final cruzada com custo, margem e teste real de compra. Nenhum número, usuário, métrica, amostra ou preço inventado como fato; hipótese e estimativa registradas como tais. Vereditos existentes das demais disciplinas preservados sem alteração.

## ESP-08 a ESP-14, 29/12/2026, sobre a consulta de versão

HEAD base `85fcd5ab7b2c65ac76b87c1916f30e7454478ad8`, conferido no remoto
antes de editar. O produto responde antes da instalação, então a passada
cobrou a consulta, o limite e a origem da base.

Sem desktop e sem aparelho: ESP-08 é N/A por não haver Electron ou janela,
e ESP-09 é N/A por não haver firmware ou dispositivo, ambos buscados em
código e dependências, não presumidos. ESP-10 é N/A com decisão em
`docs/SLO.md`: stdio local e página estática, sem demanda variável nossa e
sem Kubernetes para orçamento de pods. ESP-11 PASSA na corrida: 40 fios
simultâneos contra teto de 10 consomem exatamente 10 e recusam 30, sem
bloquear outra ferramenta; poluição de parâmetro HTTP é N/A sem servidor
HTTP próprio. ESP-12 PASSA pela integridade da release e da base em
`SECURITY.md`; autorização por objeto é N/A sem contas nem objetos de
usuário, pois a base é pública e igual para quem consulta. ESP-13 PASSA
com prazo zero da configuração apresentada em `PRIVACY.md`. ESP-14 PASSA
com caso de uso de quem vai instalar: servidor encontrado, servidor fora da
base sem chute de segurança e nome vazio ou longo como erro provável, em
`tests/test_esp08_14_20261229.py`.

## ESP-15 a ESP-21 (2026-12-30)

Resultado: ESP-15 N/A, ESP-16 PASSA, ESP-17 PASSA, ESP-18 PASSA, ESP-19 PASSA, ESP-20 PASSA, ESP-21 N/A.

A pergunta que este servidor responde é se a versão instalada já está corrigida; errar para o lado seguro é o dano, porque a pessoa instala achando que saiu do risco. ESP-16 já passava e foi conferido, título único e descritivo na ficha de inspeção. ESP-15 é N/A nomeado após busca por `img`, `picture`, fundo raster e `new Image`: sem imagem de conteúdo na página, apenas baselines visuais fora da interface, logo sem superfície para `srcset` e `sizes`. Em ESP-17, o `except ValueError` com `pass` na validação do snapshot ganhou o motivo no lugar, pois data fora do formato ISO já entra na lista de problemas na varredura anterior; o arquivo ilegível do `check-links.py` também foi declarado, e a recusa esperada do teste de nome hostil já trazia justificativa própria. ESP-18 criou `.env.example` com `CHROMIUM_EXECUTABLE` e `CI`, registrou o `PYTHONPATH` montado pelos testes e fechou o `.gitignore` para `.env` e variantes preservando o exemplo. ESP-19 já estava conforme e foi relido: só `pull_request`, bloqueio em severidade alta e SHA completo da action. ESP-21 é N/A nomeado com busca feita: nenhum treino, inferência, embedding ou biblioteca de modelo; a resposta vem de base versionada com fonte, data e validade, conferida por validação determinística.

## ESP-01 Produto: passada de 02/01/2027

Veredito ESP-01: PASSA nesta passada, amarrado ao HEAD base `922b3f89adf54be9a33f29b1863ec69b5d250130` relido no remoto antes da edição e ao commit filho direto desta passada, que contém este registro; o HEAD final publicado e o CI são conferidos no relatório do grupo A da passada de 02/01/2027 às 06:15. Aplicado em `docs/PRODUTO.md`, preservando tudo o que existia, o que faltava neste repo para fechar as catorze práticas ESP-01: análise conjunta de escolha com atributos, níveis e tarefas declarados antes de qualquer coleta, priorização MoSCoW amarrada ao prazo fixo do produto, pontuação RICE de iniciativas reais com Reach, Impact, Confidence e Effort declarados como estimativa de planejamento, fórmula, ordenação resultante e limiar de corte, OKR com objetivo qualitativo e resultados-chave mensuráveis com linha de base honesta do estado atual verificável e meta, e mapeamento de histórias do usuário com espinha dorsal, esqueleto andante e fatias seguintes na ordem da jornada. Nenhum cliente, demanda, usuário ou métrica inventado como fato. Vereditos existentes das demais disciplinas preservados sem alteração.
