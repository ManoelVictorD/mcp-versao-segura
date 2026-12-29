# Produto — mcp-versao-segura — Qual versão de servidor MCP já está corrigida?



## Persona
Quem sente a dor que este projeto resolve, no contexto de uso real
descrito no README. Sem persona inventada além do uso documentado.

## Métrica de sucesso
A tarefa principal conclui sem erro e sem vazamento: suíte verde,
console limpo, demonstração abrindo e fluxo principal executável de
ponta a ponta por um usuário novo seguindo o "Como usar".

## Critérios de aceite
- Fluxo principal funciona como documentado, com estados de erro claros.
- Nenhum dado sai do dispositivo/serviço sem necessidade declarada
  (ver PRIVACY.md quando aplicável).
- Acessível por teclado, com foco visível e movimento reduzido.
- Regressão coberta por teste automatizado no CI.

## ESP-01 Produto: práticas vigentes (passada de 26/12/2026)

Registro de produto sem número inventado: hipótese aparece como hipótese, sem amostra, usuário ou métrica afirmada. Medição é local quando existir, sem telemetria de terceiros.

### Feature toggles com ciclo de vida

Fonte: Hodgson e Fowler, Feature Toggles. Todo toggle admitido tem tipo, dono, prazo ou condição de remoção e teste nos dois estados; experimento só liga com hipótese e métrica de guarda registradas antes.

| Toggle | Tipo | Dono | Remoção | Teste nos dois estados |
|---|---|---|---|---|
| transporte streamable-http opcional, só localhost | permissão | mantenedor | remover se o uso ficar só em stdio por decisão registrada | ligado só em localhost e desligado por padrão, teste nos dois estados |
| validade da base com resposta base_vencida | ops | mantenedor | sem remoção, é trava de frescor revisada a cada re-cura nas fontes | base dentro da validade e base vencida testadas |

### Árvore de oportunidade e solução (OST)

North Star (definição registrada, sem telemetria afirmada): consultas de versão concluídas antes da instalação, com veredito instalado contra seguro e fonte datada, sem versão corrigida inventada. Definição registrada sem telemetria coletada hoje; medição local, sem inventar dado.

Oportunidades a partir da dor real:
- agente instala servidor MCP sem saber qual versão já está corrigida
- advisory sem versão corrigida na fonte vira chute na conversa
- configuração inteira do agente esconde um servidor vulnerável entre vários
- base velha continua respondendo como se fosse atual

Soluções comparadas:

| Solução | Decisão | Motivo |
|---|---|---|
| seis ferramentas locais sobre base versionada com validade | adotada | responde antes de instalar e declara o que a fonte não informa |
| consultar advisory na rede a cada chamada | descartada | quebra o uso local e expõe a configuração do agente |
| recomendar sempre a versão mais nova | descartada | mais nova nem sempre é a corrigida registrada na fonte |
| bloquear a instalação de qualquer servidor fora da base | descartada | fora da base não é o mesmo que vulnerável, e a invariante proíbe afirmar |

Hipótese e teste de suposição com limiar antes de construir: veredito em linguagem simples com fonte e validade faz a pessoa atualizar antes de instalar. Teste: configuração de exemplo com servidor abaixo da corrigida; limiar hipotético de apontar o servidor e a versão recomendada sem ler advisory bruto. Sem amostra coletada.

### Kano (hipótese, sem amostra)

Classificação hipotética nas classes obrigatória, desempenho, atrativa, indiferente e reversa, sem questionário aplicado e sem coeficiente inventado. Regra de decisão: obrigatória incompleta reprova lançamento; indiferente e reversa só permanecem ou são recusadas com a justificativa registrada.

| Funcionalidade | Classe Kano | Justificativa |
|---|---|---|
| nunca inventar versão corrigida que a fonte não informa | obrigatória | é a invariante declarada do produto |
| segredos da configuração redigidos na conferência em lote | obrigatória | configuração do agente carrega credencial |
| severidade e tipo de falha em linguagem simples | desempenho | quanto mais claro o risco, mais rápida a decisão de atualizar |
| conferência em lote da configuração inteira | desempenho | mais servidores conferidos de uma vez, menos ponto cego |
| validade da base declarada em toda resposta | atrativa | avisa do vencimento sem a pessoa perguntar |
| selo de versão segura quando instalado iguala o recomendado | atrativa | fecha a dúvida com um sinal curto |
| exportar a lista de advisories em planilha | indiferente | ajuda pouco na decisão; mantida só se custo baixo |
| tema visual da página de demonstração | indiferente | não decide versão segura; justificativa registrada |
| instalar ou atualizar o servidor pela pessoa | reversa | consulta viraria execução com credencial alheia; recusada |
| enviar a configuração do agente para serviço externo | reversa | anula o uso só local; recusada |

### CD3: custo de atraso dividido pela duração

Custo de atraso por semana em ordem de grandeza declarada como estimativa de produto, unidade relativa de 1 a 10, sem dado financeiro medido. Duração até resultado utilizável em semanas. Fila ordenada da maior para a menor razão; dependência obrigatória e item de data fixa não são substituídos pela razão.

| Item candidato | Custo de atraso por semana (estimativa) | Duração até utilizável (semanas) | CD3 |
|---|---:|---:|---:|
| guia de re-cura da base com conferência nas fontes oficiais | 9 | 1 | 9,00 |
| diff da configuração entre duas conferências | 8 | 2 | 4,00 |
| aviso local quando a validade da base se aproxima | 6 | 2 | 3,00 |
| explicação do advisory por tipo de falha com exemplo | 6 | 3 | 2,00 |
| exportação redigida do veredito para anexar em chamado | 4 | 2 | 2,00 |

### Pré-mortem

Premissa: daqui a um ano o produto fracassou de forma espetacular e pública. Causas plausíveis específicas, cada uma convertida em mitigação, sinal de alerta precoce ou decisão registrada, com dono:

- Causa: base vence e continua sendo citada como atual. Resposta: mitigação: resposta base_vencida e workflow de frescor reprovando até a re-cura; dono: mantenedor.
- Causa: fonte publica correção e a base demora a registrar. Resposta: sinal precoce: validade curta declarada; decisão: re-cura entra na fila antes de qualquer feature; dono: mantenedor.
- Causa: pessoa lê fora da base como seguro. Resposta: mitigação: invariante repetida no veredito de servidor desconhecido; dono: mantenedor.
- Causa: segredo em formato novo escapa da redação da configuração. Resposta: sinal precoce: caso de teste por formato conhecido; decisão: formato novo entra com teste na mesma passada; dono: mantenedor.
- Causa: transporte HTTP é exposto além de localhost. Resposta: mitigação: aviso de só localhost e padrão desligado; dono: mantenedor.

### Mapeamento de suposições

Cada crença classificada em desejabilidade, viabilidade ou factibilidade e posicionada por importância e evidência observável. O quadrante importante e sem evidência é testado primeiro; opinião sem observação conta como ausência de evidência.

| Suposição | Tipo | Importância | Evidência | Teste do quadrante importante sem evidência | Decisão registrada |
|---|---|---|---|---|---|
| quem instala servidor MCP quer o veredito antes de instalar | desejabilidade | alta | baixa | tarefa com configuração de exemplo e observação da ordem escolhida | perseverar se a consulta vier antes; pivotar o ponto de entrada se não vier |
| base versionada cobre os servidores que a pessoa realmente usa | viabilidade | alta | média | conferir configuração de exemplo variada e contar fora da base | perseverar com cobertura provada; ampliar a base onde faltar |
| re-cura nas fontes cabe em passada curta e repetível | factibilidade | média | média | executar a re-cura guiada e registrar o atrito | pivotar o guia se a re-cura travar |
| linguagem simples da falha muda a decisão de atualizar | desejabilidade | alta | baixa | mostrar veredito com e sem explicação e observar a escolha | perseverar se a explicação mover a decisão; reescrever se não mover |
| redação cobre os formatos de segredo da configuração | viabilidade | alta | média | suíte com segredos plantados na configuração | perseverar com cobertura provada; fechar formato que escapar |
| validade declarada evita uso de base vencida | factibilidade | média | baixa | simular base vencida e observar a reação ao aviso | reforçar o aviso se ele for ignorado no teste |

### Mapa de impacto

Objetivo mensurável no centro, atores que podem ajudar ou bloquear, impacto como mudança de comportamento observável, entregável ligado a impacto nomeado e suposição testável, sem entrega órfã. Fonte: Gojko Adzic, Impact Mapping. Replanejamento registrado quando o impacto for atingido ou a entrega não mover o comportamento.

Objetivo: consultas de versão concluídas antes da instalação, com veredito instalado contra seguro e fonte datada, sem versão corrigida inventada.

| Ator | Impacto (comportamento observável) | Entregável | Suposição testável |
|---|---|---|---|
| pessoa que instala servidor MCP | consulta a versão antes de instalar ou atualizar | guia de conferência da configuração | o veredito basta para decidir no exemplo |
| agente de IA | trata servidor fora da base como desconhecido, nunca como seguro | invariante declarada em todo retorno | a declaração muda a recomendação no cenário plantado |
| mantenedor | re-cura a base nas fontes antes do vencimento | guia de re-cura com conferência | o ciclo de re-cura é curto e repetível |
| dono da máquina | confere a configuração inteira sem expor segredo | conferência em lote redigida | a redação preserva o veredito e esconde a credencial |

## ESP-01 Produto: teste de porta falsa e sensibilidade de preço de Van Westendorp (passada de 29/12/2026)

Registro de produto sem número inventado: hipótese aparece como hipótese, sem exposição feita, sem amostra coletada e sem demanda, clique ou preço afirmado como fato. As duas práticas desta passada completam as nove do catálogo ESP-01 neste repo.

### Teste de porta falsa

Candidata ainda sem demanda provada: aviso quando um servidor já consultado ganhar advisory novo ou mudar a versão corrigida recomendada, com fonte e data do ato novo. Ponto de entrada real na demonstração, junto ao resultado da consulta de versão e da conferência em lote da configuração do agente, sugerindo disponibilidade sem cobrar por algo inexistente. Fonte: Testing Business Ideas, seção 2.5 Fake Door.

- Hipótese declarada antes da exposição: quem conferiu instalado contra seguro quer ser avisado quando a resposta envelhecer, em vez de confiar numa consulta de dezembro com a base vencendo em janeiro.
- Limiar de decisão definido antes da exposição: construir só se, na janela registrada, os pedidos de aviso forem a maioria dos cliques na porta e houver pedidos ligados a mais de um servidor da base; expostos, cliques e pedidos anotados antes de decidir.
- Clique leva a aviso honesto de que ainda não existe, com pedido de aviso opcional, sem cobrança e sem coleta além do pedido.
- Registro do resultado: hipótese, limiar, expostos, cliques e pedidos anotados nesta seção ao fim da janela; sem exposição feita até 29/12/2026, nenhum número é afirmado e a decisão fica pendente da janela.
- Retirada do artefato: a porta sai do ar ao fim da janela do teste, construída ou não a candidata, sem manter promessa no lugar onde a necessidade aparece.

### Sensibilidade de preço de Van Westendorp

Decisão de preço ainda sem faixa provada. Conceito precificado declarado antes da coleta: base de versões seguras de servidor MCP mantida com validade declarada, fonte e data em cada advisory e aviso de mudança da versão corrigida. Unidade de cobrança declarada: reais por mês, por equipe que instala servidor MCP. Perfil e tamanho da amostra: desenvolvedor e time de plataforma que instala servidor MCP com as próprias credenciais; amostra alvo declarada como estimativa de coleta: 25 respondentes desse perfil, sem amostra coletada até 29/12/2026. Fonte: CRAN, pacote pricesensitivitymeter, Van Westendorp Price Sensitivity Meter Analysis.

Quatro perguntas abertas, nesta ordem, sem valor sugerido na pergunta:
1. Barato demais a ponto de duvidar da qualidade: abaixo de que valor mensal por equipe você duvidaria que cada versão corrigida veio mesmo da fonte registrada, com data?
2. Barato: a partir de que valor a base mantida pareceria barata diante de instalar servidor vulnerável rodando com as suas credenciais?
3. Caro: a partir de que valor ela começaria a parecer cara, mas ainda cogitável a cada nova onda de advisories do MCP?
4. Caro demais para considerar: acima de que valor você nem cogitaria assinar e voltaria a conferir versão por versão na mão antes de instalar?

- Respostas fora da ordem crescente entre as quatro perguntas são contadas como inválidas, registradas com a contagem e excluídas das curvas por critério declarado antes da coleta, sem correção silenciosa do valor respondido.
- Leitura: curvas acumuladas das quatro respostas sobre a mesma escala de preço; faixa aceitável entre o ponto de barateza marginal e o ponto de encarecimento marginal; ponto de indiferença e ponto ótimo lidos só como referência de percepção, nunca como demanda provada.
- Decisão final cruzada com custo de manter o conceito, margem necessária e teste real de compra antes de qualquer preço virar oferta; percepção de preço sozinha não autoriza cobrar.
- Registro do resultado: conceito, unidade, perfil, tamanho da amostra, respostas inválidas, curvas, os quatro pontos e a decisão tomada anotados nesta seção quando a coleta rodar; sem coleta feita até 29/12/2026, nenhuma faixa é afirmada.
