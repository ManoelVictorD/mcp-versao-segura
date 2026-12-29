# Política de Segurança — mcp-versao-segura

## Reportar vulnerabilidade

Use o **Private Vulnerability Reporting** deste repositório (aba Security → Report a vulnerability) ou escreva para victorduarterabelo@gmail.com. Não abra issue pública com detalhe explorável antes da correção. Resposta inicial em até 7 dias.

## Escopo e desenho

- Servidor MCP local (stdio; HTTP/SSE só em localhost), **sem rede, sem shell, sem persistência** — nenhuma tool executa comando da configuração conferida nem acessa URL.
- A conferência de configuração é só local e redigida: valor de variável de ambiente nunca é devolvido, argumento com cara de segredo é redigido e URL aparece só pelo host.
- Validação de entrada por tool (M1), rate limit (M2), teto de resposta (M3) e saída marcada como dado/sanitizada contra prompt injection (M4).
- A invariante de domínio também é controle de segurança: a base só afirma o que a fonte registra; versão corrigida não informada nunca é inventada e servidor fora da base nunca ganha selo.
- Dependências pinadas e auditadas no CI (pip-audit, Trivy, Socket, Dependabot com cooldown); Actions fixadas por SHA com lockfile verificado.

## Versões suportadas

A versão mais recente da branch `main` e a base de dados mais recente (`data/snapshot.json`, dentro da validade). Correção de segurança sai como nova versão, com a base revalidada.

## Conferir a base e a release (29/12/2026, SSDF PS.2)

A release por tag SemVer traz `sbom.spdx.json` atestado pelo workflow.
Verificação: `gh attestation verify sbom.spdx.json --repo
ManoelVictorD/mcp-versao-segura`, com o arquivo baixado da release. Sem
atestação válida, não confie nem no código nem na base que acompanha a
versão. Revisão do processo de assinatura a cada rotação, com conferência
das permissões do workflow de release.
