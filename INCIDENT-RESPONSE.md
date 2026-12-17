# Plano de resposta a incidente — mcp-versao-segura

Responsável: Manoel Victor Duarte (mantenedor). Canal privado: Private Vulnerability Reporting do repositório ou victorduarterabelo@gmail.com.

## Cenários e primeira ação

1. **Veredito errado servido** (selo em versão vulnerável ou versão inventada na base): corrigir a base/código na mesma passada, versionar (`scripts/update_snapshot.py`), rodar `check_data.py` + testes de veredito/invariante, publicar e registrar no CHANGELOG o que foi servido e por quanto tempo. A falha vira teste novo antes do fechamento.
2. **Segredo ecoado na conferência de configuração:** tratar como vazamento — corrigir a redação, adicionar o padrão ao teste adversário, avisar no CHANGELOG para quem conferiu configuração rotacionar a chave exposta e registrar a causa no THREAT-MODEL.
3. **Base vencida sem re-cura:** atualizar a base nas fontes oficiais com nova validade; enquanto vencida, as respostas já declaram `base_vencida` e o frescor reprova — nunca estender validade sem re-curar.
4. **Dependência comprometida (CVE/MAL-*):** pin corrigido ou remoção, CI completo verde, nota no CHANGELOG; se a versão afetada foi distribuída, aviso no README.
5. **Canário A49 disparado** (quando plantado): tratar como sondagem — revisar acessos, issues, PRs e histórico recente; rotacionar qualquer credencial que porventura exista no ambiente (o repo não guarda nenhuma).
6. **Demo Pages comprometida/defaced:** republicar a partir da `main` verificada, conferir CSP/security.txt ao vivo e o console silencioso.

## Regras

- Nada é declarado resolvido sem re-verificação com evidência (teste/CI/leitura ao vivo).
- Segredo nunca é "apagado e esquecido": se algo vazar, rotaciona-se na origem e o histórico é tratado como comprometido.
- Pós-incidente: causa raiz e controle novo entram no THREAT-MODEL e na matriz de testes na mesma passada.
