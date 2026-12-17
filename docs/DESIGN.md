# DESIGN — mcp-versao-segura

## Identidade

**Ficha de inspeção em terminal marrom-café.** O produto é uma inspeção
de versão antes de instalar: a demo é a ficha carimbada dessa inspeção,
não um dashboard genérico. Papel pautado não, vidro não: café escuro,
âmbar queimado de carimbo e selo verde circular de "versão segura"
levemente torto, como carimbo de verdade. Nunca a paleta Armadaine
(`#0A1628`/`#00D4B8`/`#FFB020`).

## Tokens (CSS custom properties em `docs/styles.css`)

| Token | Valor | Uso |
|---|---|---|
| `--cafe-950` | `#140c07` | fundo da página |
| `--cafe-900` | `#1d130c` | superfícies e cartões |
| `--cafe-800` | `#2a1b11` | ficha do herói |
| `--papel` | `#f3e7d7` | texto principal (contraste AA sobre café) |
| `--papel-suave` | `#d9c6ab` | texto secundário |
| `--ambar-queimado` | `#e08a2e` | acento próprio, títulos de ficha, CTA |
| `--selo-verde` | `#35b06a` | selo "versão segura" e veredito seguro |
| `--alerta` | `#e4572e` | veredito vulnerável (sempre com texto, nunca só cor) |
| `--linha` | `#54381f` | bordas e divisórias tracejadas de ficha |
| `--fonte-terminal` | DejaVu Sans Mono | números, versões, carimbos |
| `--fonte-texto` | DejaVu Sans | corpo |

## Componentes e estados

- **Selo circular** no topo e **selo grande** na ficha: verde, texto
  junto do símbolo (cor nunca é o único sinal).
- **Tabela instalado × seguro**: corrigida, recomendada, severidade e a
  falha em linguagem simples; rolagem horizontal contida no mobile.
- **Vereditos**: segura (verde), vulnerável (alerta), atualizar e
  desconhecido (âmbar) — sempre com título e explicação.
- **Estados**: carregando (skeleton da ficha com aria-busy, sem salto de layout), vazio (config não colada, com próxima ação), erro
  (JSON inválido/base não carregou, com recuperação), sucesso (resumo
  da conferência), foco de teclado visível, `prefers-reduced-motion`.
- **Dados extremos**: nome/versão longos quebram sem estourar
  (`overflow-wrap`), lista de servidores limitada a 100 na conferência,
  texto do usuário entra só por `textContent` (sem `innerHTML`).

## Gate visual

Screenshot desktop 1440×900, tablet 768×1024 e mobile 390×844 olhados,
regressão visual com baselines em `tests/visual-baselines/`, axe sem
violação critical/serious e console totalmente silencioso nos 3
viewports — tudo no job `console` do CI.
