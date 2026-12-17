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
