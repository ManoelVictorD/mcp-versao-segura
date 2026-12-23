# Runbook de operacao: mcp-versao-segura

Superficie operada: servidor MCP local em Python, entrada
python -m mcp_versao_segura ou comando mcp-versao-segura, ferramentas
versao_segura_consultar, versao_segura_conferir_instalado,
versao_segura_conferir_config, versao_segura_listar,
versao_segura_advisories e versao_segura_base_info em
src/mcp_versao_segura/tools.py. A base de advisories e o snapshot
versionado em src/mcp_versao_segura/data/snapshot.json, com fonte, data
e validade. Demonstracao estatica no GitHub Pages.

## Sintomas

- Resposta recomendando versao antiga de servidor MCP, ou advisory
  conhecido ausente da consulta.
- Ferramenta respondendo base vencida, ou o workflow de frescor
  falhando sem push novo.
- Conferencia de configuracao do agente devolvendo segredo em claro.
  Trate como critico: a conferencia e local e redigida por desenho.
- Cliente MCP nao subindo o servidor, ou ferramenta sumindo da lista.
- Demonstracao do Pages fora do ar ou mostrando base diferente da do
  pacote.

## Diagnostico com comandos do repo

```bash
python3 -m pip install -e ".[dev]"
python -c "import mcp_versao_segura"
python scripts/check_frescor.py
python scripts/check_data.py
python -m pytest -q
curl -I https://manoelvictord.github.io/mcp-versao-segura/
```

- Base vencida: check_frescor.py e o workflow frescor-dados.yml dizem
  a validade. Confira versao_segura_base_info no cliente MCP para ver
  fonte e data que o processo carregado enxerga, porque processo
  antigo continua com snapshot antigo em memoria.
- Segredo em claro: reproduza somente com configuracao ficticia,
  confira a redacao em src/mcp_versao_segura/sanitize.py e a validacao
  em src/mcp_versao_segura/validation.py. Nunca cole configuracao real
  em issue para provar o defeito.
- Servidor nao sobe: rode o import acima fora do cliente MCP para
  separar erro de pacote de erro de cadastro no cliente. Transporte e
  stdio local, sem rede por padrao.

## Mitigacao

- Advisory novo ou validade vencida: atualize a base com
  python scripts/update_snapshot.py, confira fonte, data e validade
  no snapshot, rode python scripts/sync_demo_data.py para a
  demonstracao acompanhar o pacote e so entao publique.
- Redacao quebrada: pare de recomendar a conferencia de configuracao
  ate a correcao com teste adversarial verde. O workflow
  adversarial-ia.yml cobre injecao e vazamento pela ferramenta.
- Cliente com processo velho: reinicie o servidor MCP no cliente apos
  atualizar o pacote. Snapshot novo em disco nao entra em processo ja
  rodando.
- Nunca edite snapshot.json na mao sem fonte e data: resposta sem
  procedencia e pior que resposta vencida declarada.

## Rollback

Volte pacote e snapshot juntos para a tag boa anterior, reinicie o
servidor no cliente MCP e confira versao_segura_base_info. A
demonstracao volta com o redeploy do commit anterior no Pages,
conforme docs/ROLLBACK.md. Rollback nao estende validade de base: se
a base antiga ja venceu, ela responde vencida e isso esta correto.

## Subida e verificacao de saude

Saude exige pytest verde, check_frescor e check_data passando,
servidor subindo no cliente MCP, versao_segura_base_info mostrando
fonte e validade vigentes, uma consulta conhecida retornando a versao
corrigida esperada e a demonstracao em HTTP 200. O workflow
uptime.yml confere a demonstracao.

## Limiares do SLO

Neste servidor, docs/SLO.md reserva 1% de orcamento mensal de erro
das verificacoes de
uptime da demonstracao. Base vencida nao consome orcamento em
silencio: o frescor falha antes e a ferramenta declara a validade em
cada resposta.

## Escalacao e contato

Dono: ManoelVictorD. Advisory faltando ou versao errada entra por
issue com o template do repo (SUPPORT.md), citando servidor, versao e
fonte publica. Vazamento de segredo pela conferencia segue o relato
privado do SECURITY.md, sem configuracao real anexada. Pos-incidente
sem culpa: causa, impacto, correcao e trava nova no CHANGELOG.
