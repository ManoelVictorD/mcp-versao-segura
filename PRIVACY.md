# Privacidade — mcp-versao-segura — Qual versão de servidor MCP já está corrigida?

- **Telemetria de terceiros: nenhuma.** Sem analytics, pixel ou fonte
  externa rastreável na demonstração.
- **Dado local fica local.** O que a interface guarda no navegador
  (localStorage/IndexedDB, quando usa) serve só ao funcionamento no
  próprio dispositivo, com expiração e caminho de apagar/exportar na
  própria interface quando há dado do usuário.
- **Minimização:** só o campo necessário à tarefa; nada de CPF, senha
  ou dado sensível em log, URL ou armazenamento em claro.
- **Base legal e finalidade:** execução da tarefa pedida pelo usuário;
  nenhum compartilhamento com terceiros além do serviço que o próprio
  usuário configurar explicitamente.
- **Direitos:** apagar os dados locais do navegador encerra o
  tratamento local; dúvidas pelo canal do SECURITY.md.

## O que fica da consulta de versão (29/12/2026, A190 e A192)

A consulta lê a base versionada local e a configuração que a pessoa usuária
apresenta para conferência, com segredos redigidos na saída. Finalidade:
responder se a versão instalada já está corrigida. Prazo: nada da
configuração apresentada é gravado pelo servidor; ela vive na chamada e
termina com a resposta, sem cópia nossa para eliminar depois e sem
conservação pelo artigo 16 da LGPD. A base de advisories é dado público de
vulnerabilidade, retida enquanto vigente, com validade declarada na própria
resposta. Impacto (artigos 5, XVII, e 38): não há operação de risco alto
sobre pessoa neste fluxo, sem coleta sobre pessoa e sem decisão automatizada
sobre ela; o cuidado nomeado é não colar configuração com segredo em canal
público, porque a redação protege a saída, não o canal de quem cola.
