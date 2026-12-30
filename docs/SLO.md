# SLO e recuperação — mcp-versao-segura — Qual versão de servidor MCP já está corrigida?

- **Objetivo:** demonstração/serviço disponível e íntegro; orçamento
  de erro mensal de 1% das verificações de uptime (quando há uptime).
- **Detecção:** workflow de uptime/console do CI; falha abre alerta e
  só fecha com recuperação verificada, nunca por silêncio.
- **Recuperação:** rollback pela release anterior (docs/ROLLBACK.md);
  dado local do usuário não é tocado pela recuperação.
- **Revisão:** SLO e orçamento revistos a cada rotação de especialistas.

## Capacidade sem servidor de demanda (29/12/2026, A190 e A192)

Este produto é servidor MCP local em stdio e página estática, sem serviço
com demanda variável operado por nós: 0 processos residentes nossos, 0
conexões de terceiros para drenar. O número próprio de capacidade é o teto
de 120 chamadas por minuto por ferramenta, com corrida paralela consumindo
exatamente o teto em teste de 29/12/2026, para o agente em loop não virar
rajada contra a base local. Pico de leitura da página é do GitHub Pages.
Não há Kubernetes nem réplica no repositório, buscado em 29/12/2026, logo
orçamento de interrupção de pods é N/A por superfície inexistente.

## Quando chamar uma pessoa (ESP-20, 2026-12-30)

Neste repositório, chamar uma pessoa exige urgência, ação possível e impacto visível juntos. Urgência é a base respondendo que uma versão vulnerável está corrigida, ou servindo dado vencido como se estivesse dentro da validade. Ação possível é quem atender conseguir retirar a resposta, rebaixar o rótulo da fonte ou publicar base corrigida antes de mais instalações. Impacto visível é o usuário vendo o selo de seguro e instalando o servidor exposto. Servidor fora da base respondido com honestidade, fonte secundária bem rotulada e falha de ferramenta de QA não chamam ninguém; viram registro, porque não afirmam segurança que não existe.
