# THREAT-MODEL.md — mcp-versao-segura

Servidor MCP local, somente leitura, sem rede, sem shell, sem persistência. A superfície é: argumentos das 6 tools (incluindo o JSON de configuração do agente, que pode conter segredo), a base versionada (`data/snapshot.json`), a demo estática do Pages e a cadeia de CI/CD. Os ativos críticos são **integridade do veredito** (selo de versão segura em versão vulnerável causa comprometimento da máquina) e **confidencialidade da configuração conferida** (chave ecoada na resposta vira vazamento, o mesmo padrão do CVE-2026-143959).

## Ameaças e controles

| Ameaça | Controle | Evidência |
|---|---|---|
| Selo de versão segura em versão vulnerável | Veredito por comparação de versão contra corrigida/recomendada; desconhecido e sem-versão nunca ganham selo | `snapshot.py:veredito`; testes de veredito |
| Base inventando advisory/versão | Esquema fechado + invariante validada na carga (CVE-2026-143959 e MAL-2026-21794 sem versão corrigida) | `validar_snapshot`; teste de base adulterada |
| Base vencida servida como atual | Validade na base, `base_vencida` em toda resposta, frescor agendado reprovando | `scripts/check_frescor.py`; workflow `frescor-dados.yml` |
| Segredo da configuração ecoado/exfiltrado | Conferência só local; env só pelo nome da chave; argumento com cara de segredo redigido; URL só pelo host; caminho local nunca ecoado | `conferir_config`; testes adversários com segredo e URI em pedaços |
| Execução de comando via configuração (o padrão do advisory do mcp-server-git) | Nenhuma tool executa comando nem acessa URL; comando da config é só lido e reduzido ao nome | `snapshot.py`; schema das tools sem campo de comando/URL (E2E) |
| Prompt injection via nome/config/saída (LogLurking) | Marcador de dado em toda resposta + neutralização de linhas-instrução (M4), recursivo com teto de profundidade | `sanitize.py`; testes adversários + mutantes |
| Entrada hostil (nome, versão, config gigante, campo extra) | Pydantic `extra="forbid"`, formatos fechados, teto de 64 KB e de 100 servidores (M1) | `validation.py`; testes de validação + fuzz |
| Rajada de chamadas / amplificação | Rate limit por tool 120/min (M2); teto de resposta (M3) | `rate_limit.py`; teste de rajada |
| Exposição na rede sem autenticação | HTTP/SSE só localhost; host externo recusado na CLI e em `server.run()` | `__main__.py`, `server.py`; testes de regressão |
| Segredo vazado no repo/histórico | Gitleaks (histórico completo) + TruffleHog com verificação; pre-commit; push protection | workflows `ci.yml`/`secret-scan.yml` |
| Dependência/pacote malicioso (padrão MAL-2026-21794) | Pins exatos, pip-audit, Trivy, Socket, Dependabot com cooldown de 7 dias, SBOM | CI bloqueante |
| Workflow comprometido (injeção, pin trocado) | Actions por SHA + `actions.lock` (workflows + dependencies), Zizmor, permissões mínimas, `timeout-minutes` em todo job, sem `pull_request_target` | `.github/workflows/` |
| Demo Pages com XSS/clickjacking | CSP restritiva, frame-buster, sem `innerHTML` (só `textContent`), ZAP baseline, console silencioso (A39) | `docs/`; workflows `zap.yml`, gate visual |
| Sondagem silenciosa do repo | Canary token A49 (plantado, ver abaixo) | trava `canary-trava.yml` |

## Canário (A49)

- **Canary token (A49) plantado em 17/12/2026:** https://bpdta9rbfnb2a27bcpdmakkr0.canarytokens.com/ —
  tripwire de detecção (web bug, memo conforme o repositório); se
  alguém acessar, o alerta chega ao e-mail do mantenedor. Nunca
  acessada por nós; a trava `canary-trava` confere a presença aqui e
  no README sem acessar a URL.

## A57–A64 — cobertura por catálogo (baseline v2.24)

- **A57 catálogo de ameaças:** superfície mapeada acima; linhas sem superfície (upload, autenticação, banco, pagamento, multi-tenant) são N/A por superfície inexistente, não por improbabilidade.
- **A58 ASVS por risco:** nível proporcional a servidor local somente-leitura que lê configuração com segredo; validação, redação de saída e rate limit cobertos por teste.
- **A59 LLM/agente/MCP:** prompt injection tratada em M4; nenhuma tool executa ação, escreve estado ou acessa rede — agência zero por desenho; instruções do servidor mandam tratar a saída como dado, nunca inventar versão e nunca repetir segredo.
- **A60 KEV ∩ inventário:** dependências pinadas e auditadas no CI (pip-audit/Trivy/Socket); inventário no SBOM gerado a cada push.
- **A61 SLSA/proveniência:** build reproduzível a partir do fonte público; SBOM no CI; sem artefato binário distribuído (N/A release assinada nesta versão).
- **A62 superfícies:** cloud/K8s/IoT/mobile/desktop inexistentes; única superfície web é a demo estática do Pages (CSP + ZAP).
- **A63 humano:** CODEOWNERS exige revisão do mantenedor em workflows e `data/`; PVR para reporte privado.
- **A64 detecção/resposta exercitada:** INCIDENT-RESPONSE.md com cenários (veredito errado, segredo ecoado, base vencida, canário disparado); uptime da demo monitorado por workflow.

## Riscos residuais nomeados

| Risco | Tratamento |
|---|---|
| Advisory novo fora da base | Validade curta (2027-01-16) + frescor reprovando; ausência declarada como desconhecido, nunca selo |
| Canário A49 plantado em 17/12/2026 | URL no README e acima; trava `canary-trava` confere presença sem acessar |
| Modelo consumidor ignora o veredito e instala mesmo assim | Explicação em linguagem simples em toda resposta reduz, não elimina — limite honesto no README |
| Configuração com formato não reconhecido | Declarado como erro/entrada inválida, nunca presumido seguro |

## Rate limit (fechamento da quíntupla, 17/12/2026)

O limite é **global por tool** no processo do servidor (janela fixa
por ferramenta), não por cliente: o MCP roda local via stdio, sem
identidade de chamador confiável para chavear por cliente. Um
chamador abusivo local pode, portanto, consumir a cota da tool e
afetar chamadas legítimas no mesmo processo — risco aceito e
documentado para o modelo local; quem expuser o servidor em rede
precisa de limite por cliente no gateway, fora deste escopo.
