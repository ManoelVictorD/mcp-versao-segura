# Matriz de testes — mcp-versao-segura (A65)

64 testes automatizados expandidos dos `parametrize` (tools, validação,
adversário, E2E MCP real, elevação e regressão), coverage medido
**89,96%** com `fail_under = 89` (ratchet; meta ≥ 90).

Regra: camada só é declarada com evidência localizável (arquivo de teste,
job de CI ou leitura ao vivo); o resto é **GAP** nomeado ou **N/A** por
superfície inexistente — nunca por improbabilidade, custo ou conveniência.

| Camada | Estado | Evidência / justificativa |
|---|---|---|
| Unidade | ✅ | 64 testes: veredito, config redigida, validação, sanitização, elevação |
| Componente | ✅ | tools via lógica pura + registro no SDK (`test_regressao_auditoria.py`) |
| Integração | ✅ | handshake MCP real com cliente do SDK (`tests/test_e2e_mcp.py`) |
| Contrato/API | ✅ | schema Pydantic `extra=forbid` por tool + lista de tools no E2E |
| Sistema | ✅ | Streamable HTTP em localhost ponta a ponta no E2E |
| E2E/UI | ✅ | demo com console-check + interação nos 3 viewports no CI |
| Acessibilidade | ✅ | axe-core real (`scripts/axe-check.mjs`, critical/serious reprova) + foco visível |
| Visual/regressão | ✅ | baselines desktop/tablet/mobile versionadas + diff no CI (`scripts/visual_regression.py`), screenshots olhados |
| Performance | ✅ | budget de bytes da demo (`scripts/perf-budget.mjs`) + rate limit testado |
| Carga | GAP nomeado | sem teste de carga dedicado (servidor local somente-leitura, sem SLO público) |
| Estresse | GAP nomeado | rajada coberta no rate limit; sem estresse além dele |
| Soak | GAP nomeado | sem soak de longa duração do servidor stdio/HTTP |
| Spike | GAP nomeado | sem teste de pico súbito além da rajada do rate limit |
| Segurança SAST | ✅ | Ruff, Bandit, CodeQL security-extended, Semgrep no CI |
| Segurança DAST | ✅ | ZAP baseline na demo publicada (`zap.yml`) |
| Segurança IAST | N/A | sem aplicação web servida com login; MCP local + demo estática |
| SCA | ✅ | pip-audit, Trivy, Socket, SBOM, Dependabot com cooldown, Actions por SHA + `actions.lock` |
| Secret scan | ✅ | Gitleaks histórico + TruffleHog + pre-commit |
| Fuzz | ✅ | `fuzz/fuzz_validate.py` (5000 runs) + workflow `fuzz.yml` |
| Pentest | GAP nomeado | sem pentest dedicado; adversário M4/redação testado |
| Mutação | ✅ | mutação dirigida break 100%, 5/5 mutantes mortos (`scripts/mutation_check.py`, workflow agendado) |
| Property-based | ✅ | Hypothesis na sanitização e na conferência de config |
| Snapshot | ✅ | base versionada validada + sincronia demo + frescor/validade (`check_data.py`, `check_frescor.py`) |
| Compatibilidade | GAP nomeado | Python 3.12.16 pinado; sem matriz de clientes MCP/navegadores |
| Dispositivo | GAP nomeado | demo sem teste em dispositivo real |
| Responsivo | ✅ | 3 viewports no gate visual (1440×900, 768×1024, 390×844), overflow conferido |
| Offline/PWA | N/A | sem PWA; servidor local já opera offline |
| Migração/dados | GAP nomeado | troca de versão da base sem teste de migração automatizado |
| Backup/restore | N/A | sem persistência própria; base é arquivo versionado no repo |
| Caos/resiliência | GAP nomeado | sem injeção de falha (base inválida reprova na partida — validado) |
| Observabilidade | ✅ | uptime da demo + Scorecard; respostas com fonte/data/validade |
| Aceitação/UAT | GAP nomeado | sem UAT formal; invariante nada-inventado testada |
| Regressão | ✅ | suíte completa no CI + `tests/test_regressao_auditoria.py` |
| Smoke/sanidade | ✅ | uptime da demo + E2E MCP no CI |
| Exploratório | GAP nomeado | sem sessão charter registrada |
| i18n | N/A | produto pt-BR por desenho |
| Usabilidade | GAP nomeado | sem teste com usuário/modelo real além do E2E |
| Conformidade LGPD | ✅ | nenhuma tool coleta dado pessoal; segredo da config nunca devolvido |
| Firmware/HIL | N/A | nenhuma superfície de hardware/firmware |
| Console silencioso (A39) | ✅ | `scripts/check_console.py` nos 3 viewports no CI |

## Gate dos 9 auditores (AUD-01–AUD-09, nascimento)

| Auditor | Veredito | Evidência |
|---|---|---|
| AUD-01 Design/personalidade | PASSA | ficha de inspeção em terminal marrom-café + âmbar queimado + selo verde; tokens em `docs/DESIGN.md`; sem paleta Armadaine (teste) |
| AUD-02 Layout visual | PASSA | screenshots desktop/tablet/mobile olhados, sem sobreposição/corte/overflow; baselines versionadas |
| AUD-03 UX/responsivo | PASSA | tarefa principal (inspecionar + conferir config) executada nos 3 viewports pelo console-check |
| AUD-04 Acessibilidade/performance | PASSA | axe 0 critical/serious; performance budget dentro do teto; foco visível |
| AUD-05 Front-end | PASSA | sem `innerHTML` (teste), console zero, UI ≤ 500 linhas por arquivo |
| AUD-06 Back-end | PASSA | validação M1, redação de segredo, rate limit e adversários testados |
| AUD-07 Full-stack | PASSA | E2E MCP real stdio + Streamable HTTP; demo sobre a mesma base sincronizada |
| AUD-08 Arsenal/referências | PASSA | modelo piso-2027-mcp replicado no nível (CI, trava, matriz) com identidade e domínio próprios, resíduo zero conferido por grep |
| AUD-09 Cético independente | PASSA | tentou desprovar: base adulterada, segredo ecoado, URI com userinfo, nome-instrução — tudo barrado; canário A49 plantado em 17/12/2026 (auditoria recorrente), sem ressalva; veredito completo em `docs/AUDITORIA-ESPECIALIZADA.md` |
