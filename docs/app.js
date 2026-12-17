/* mcp-versao-segura — demo da ficha de inspeção.
   Sem innerHTML: todo dado entra por textContent/createElement.
   A conferência de configuração roda só no navegador; nada é enviado. */
"use strict";

const FERRAMENTAS = [
  ["versao_segura_consultar(nome)", "Versão corrigida e recomendada, severidade e a falha em linguagem simples."],
  ["versao_segura_conferir_instalado(nome, versão)", "Instalado × seguro: vulnerável, atualizar ou selo de versão segura."],
  ["versao_segura_conferir_config(config_json)", "Lote da configuração do agente, só local e redigida — segredo nunca volta."],
  ["versao_segura_listar()", "Servidores e releases da base versionada."],
  ["versao_segura_advisories(severidade?)", "Advisories registrados, sem versão inventada."],
  ["versao_segura_base_info()", "Versão, validade e a invariante da base."],
];
const EXEMPLO = {
  mcpServers: {
    git: { command: "uvx", args: ["mcp-server-git==2.6.0"], env: { GITHUB_TOKEN: "(só o nome aparece)" } },
    atualizado: { command: "npx", args: ["-y", "mcp-server-git@2.8.0"] },
    desconhecido: { command: "npx", args: ["-y", "pacote-qualquer@1.0.0"] },
  },
};
let base = null;

function el(tag, classe, texto) {
  const no = document.createElement(tag);
  if (classe) no.className = classe;
  if (texto !== undefined) no.textContent = texto;
  return no;
}
function normalizar(nome) {
  let texto = String(nome).trim().toLowerCase().replaceAll("_", "-");
  if (texto.startsWith("@") && texto.includes("/")) texto = texto.split("/").slice(1).join("/");
  return texto;
}
function parseVersao(versao) {
  const achado = /^v?(\d+(?:\.\d+){0,3})/.exec(String(versao).trim());
  if (!achado) return null;
  const partes = achado[1].split(".").map(Number);
  while (partes.length < 4) partes.push(0);
  return partes;
}
function comparar(a, b) {
  const pa = parseVersao(a), pb = parseVersao(b);
  if (!pa || !pb) return null;
  for (let i = 0; i < 4; i++) if (pa[i] !== pb[i]) return pa[i] > pb[i] ? 1 : -1;
  return 0;
}
function buscar(nome) {
  if (!base) return null;
  const alvo = normalizar(nome);
  return base.servidores.find(
    (s) => normalizar(s.nome) === alvo || (s.aliases || []).some((a) => normalizar(a) === alvo),
  ) || null;
}
function veredito(registro, instalada) {
  if (!registro) return ["desconhecido", "Fora da base — sem selo",
    "Este servidor não está na base versionada. Ausência na base não é garantia de segurança: confira a origem do pacote e os advisories oficiais antes de instalar."];
  if (!registro.versao_corrigida) return ["desconhecido", "Sem versão corrigida conhecida",
    "A fonte não informa versão corrigida; nenhuma versão é tratada como segura por esta base."];
  if (!instalada || comparar(instalada, registro.versao_corrigida) === null)
    return ["desconhecido", "Versão instalada não identificada",
      `Fixe a versão na configuração. Corrigida: ${registro.versao_corrigida}; recomendada: ${registro.versao_recomendada}.`];
  if (comparar(instalada, registro.versao_corrigida) < 0)
    return ["vulneravel", `Vulnerável — instalada ${instalada}`,
      `Abaixo da corrigida ${registro.versao_corrigida} (${registro.tipo_falha}). Atualize para ${registro.versao_recomendada} antes de usar.`];
  if (comparar(instalada, registro.versao_recomendada) < 0)
    return ["atualizar", `Corrigida, mas atualizar — instalada ${instalada}`,
      `Já passou da correção ${registro.versao_corrigida}, mas a release seguinte completou correções abertas: suba para ${registro.versao_recomendada}.`];
  return ["segura", `✓ versão segura — instalada ${instalada}`,
    `Na versão recomendada ${registro.versao_recomendada} ou acima, segundo esta base.`];
}
function mostrarVeredito(destino, registro, instalada, rotulo) {
  const [classe, titulo, texto] = veredito(registro, instalada);
  const caixa = el("div", `veredito ${classe}`);
  caixa.append(el("h3", "", rotulo ? `${rotulo}: ${titulo}` : titulo), el("p", "", texto));
  if (registro) caixa.append(el("p", "", `${registro.explicacao_simples} Severidade: ${registro.severidade}. Fonte: ${registro.fonte_data}.`));
  destino.replaceChildren(caixa);
  return classe;
}
function estado(destino, tipo, texto) {
  const caixa = el("div", `veredito ${tipo === "erro" ? "vulneravel" : "desconhecido"}`);
  caixa.append(el("h3", "", tipo), el("p", "", texto));
  destino.replaceChildren(caixa);
}

function renderizar() {
  document.getElementById("num-validade").textContent = base.validade_ate.split("-").reverse().join("/");
  const corpo = document.getElementById("corpo-tabela");
  corpo.replaceChildren(...base.servidores.map((s) => {
    const linha = document.createElement("tr");
    linha.append(el("td", "", s.nome), el("td", "versao", s.versao_corrigida || "—"),
      el("td", "versao", s.versao_recomendada || "—"), el("td", "", s.severidade),
      el("td", "", s.explicacao_simples));
    return linha;
  }));
  document.getElementById("estado-tabela").textContent =
    `sucesso: base ${base.versao} carregada · gerada em ${base.gerado_em} · válida até ${base.validade_ate}`;
  const carregando = document.getElementById("carregando-base");
  carregando.setAttribute("aria-busy", "false");
  carregando.querySelector(".skeleton")?.remove();
  document.getElementById("grade-advisories").replaceChildren(...base.advisories.map((a) => {
    const cartao = el("article", "cartao");
    cartao.append(el("h3", "", a.id), el("p", "", a.explicacao_simples),
      el("p", "meta", `${a.data} · ${a.servidor} · severidade: ${a.severidade}`),
      el("p", "meta", a.versao_corrigida ? `Versão corrigida: ${a.versao_corrigida}` : "Versão corrigida: não informada na fonte (nunca inventada)."));
    return cartao;
  }));
  document.getElementById("rodape-fonte").textContent =
    `Fonte: ${base.fonte_nome} (${base.fonte_data}). Base ${base.versao}, válida até ${base.validade_ate}.`;
  mostrarVeredito(document.getElementById("resultado"), buscar("mcp-server-git"), "2.6.0");
}

function extrairPacote(entrada) {
  const args = Array.isArray(entrada.args) ? entrada.args.filter((a) => typeof a === "string") : [];
  for (const arg of args) {
    const achado = /^(@?[A-Za-z0-9][A-Za-z0-9._/-]*?)(?:@|==|~=|>=)(v?\d+(?:\.\d+){0,3})$/.exec(arg.trim());
    if (achado) return [achado[1], achado[2].replace(/^v/, "")];
  }
  const solto = args.find((a) => !a.startsWith("-") && !a.startsWith("/") && /[-_/]/.test(a));
  return [solto || null, null];
}
function conferirConfig() {
  const destino = document.getElementById("resultado-config");
  const texto = document.getElementById("campo-config").value.trim();
  if (!texto) return estado(destino, "vazio", "Cole a configuração JSON ou use o exemplo para ver a ficha preenchida.");
  let config;
  try { config = JSON.parse(texto); } catch { return estado(destino, "erro", "JSON inválido: confira vírgulas e chaves e tente de novo. Nada foi enviado."); }
  const servidores = config && (config.mcpServers || config.servers);
  if (!servidores || typeof servidores !== "object" || !Object.keys(servidores).length)
    return estado(destino, "erro", "Nenhum servidor encontrado: esperado um objeto em mcpServers.");
  const caixas = [];
  let seguras = 0;
  for (const [chave, entrada] of Object.entries(servidores).slice(0, 100)) {
    const caixa = el("div", "");
    if (!entrada || typeof entrada !== "object") { estado(caixa, "erro", `${chave}: entrada inválida.`); caixas.push(caixa); continue; }
    const [pacote, versao] = extrairPacote(entrada);
    const registro = buscar(pacote || chave) || buscar(chave);
    if (mostrarVeredito(caixa, registro, versao, chave) === "segura") seguras++;
    const env = entrada.env && typeof entrada.env === "object" ? Object.keys(entrada.env) : [];
    if (env.length) caixa.firstChild.append(el("p", "", `Variáveis (só nomes, valores nunca exibidos): ${env.join(", ")}`));
    caixas.push(caixa);
  }
  const resumo = el("p", "estado", `sucesso: ${caixas.length} servidor(es) conferidos só no navegador · ${seguras} com selo de versão segura`);
  destino.replaceChildren(resumo, ...caixas);
}

document.getElementById("grade-ferramentas").replaceChildren(...FERRAMENTAS.map(([nome, desc]) => {
  const cartao = el("article", "cartao");
  cartao.append(el("h3", "", nome), el("p", "", desc));
  return cartao;
}));
document.getElementById("campo-config").value = JSON.stringify(EXEMPLO, null, 2);
document.getElementById("form-inspecao").addEventListener("submit", (evento) => {
  evento.preventDefault();
  const nome = document.getElementById("campo-nome").value;
  const versao = document.getElementById("campo-versao").value;
  if (!base) return estado(document.getElementById("resultado"), "carregando", "A base ainda está carregando; tente em instantes.");
  mostrarVeredito(document.getElementById("resultado"), buscar(nome), versao);
});
document.getElementById("btn-conferir").addEventListener("click", conferirConfig);
document.getElementById("btn-exemplo").addEventListener("click", () => {
  document.getElementById("campo-config").value = JSON.stringify(EXEMPLO, null, 2);
  conferirConfig();
});
fetch("data/snapshot.json")
  .then((resposta) => { if (!resposta.ok) throw new Error(String(resposta.status)); return resposta.json(); })
  .then((dados) => { base = dados; renderizar(); conferirConfig(); })
  .catch(() => {
    document.getElementById("estado-tabela").textContent = "erro: não foi possível carregar a base; recarregue a página.";
    const carregando = document.getElementById("carregando-base");
    carregando.setAttribute("aria-busy", "false");
    carregando.querySelector(".skeleton")?.remove();
    estado(document.getElementById("resultado"), "erro", "A base não carregou. Recarregue a página; nenhum dado foi enviado.");
  });
