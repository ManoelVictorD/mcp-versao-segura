"""Base versionada de advisories MCP e conferência instalado × seguro.

Invariante central: a base só afirma o que a fonte registra. Servidor,
advisory ou versão que a fonte não informa fica ``null`` e declarado —
nunca inventado. ``validar_snapshot`` falha se a base quebrar o esquema
fechado, perder fonte/data/validade ou carregar texto-instrução.

A conferência de configuração lê o JSON só localmente, nunca executa
comando, nunca acessa URL e nunca devolve valor de segredo: variáveis
de ambiente aparecem só pelo nome da chave, argumentos com cara de
segredo são redigidos e URL aparece só pelo host.
"""

from __future__ import annotations

import json
import re
from datetime import date
from pathlib import Path
from urllib.parse import urlsplit

from .sanitize import sanitize_text

MAX_RESPOSTA = 65536
MAX_SERVIDORES_CONFIG = 100
_DATA = Path(__file__).resolve().parents[2] / "data" / "snapshot.json"

CAMPOS_TOPO = {
    "versao",
    "gerado_em",
    "validade_ate",
    "fonte_nome",
    "fonte_data",
    "servidores",
    "advisories",
    "releases",
}
CAMPOS_SERVIDOR = {
    "nome",
    "aliases",
    "versao_corrigida",
    "versao_recomendada",
    "severidade",
    "tipo_falha",
    "explicacao_simples",
    "advisory_ids",
    "fonte_data",
    "observacao",
}
CAMPOS_ADVISORY = {
    "id",
    "servidor",
    "data",
    "severidade",
    "tipo_falha",
    "explicacao_simples",
    "versao_corrigida",
    "observacao",
}
CAMPOS_RELEASE = {"versao", "data", "resumo"}
_VERSAO_RE = re.compile(r"^v?\d+(\.\d+){0,3}([-+][0-9A-Za-z.-]+)?$")
# nome@1.2.3 (npm), nome==1.2.3 / nome~=1.2.3 (pip/uv), @escopo/nome@1.2.3
_PACOTE_VERSAO_RE = re.compile(
    r"^(?P<pacote>@?[A-Za-z0-9][A-Za-z0-9._/-]*?)(?:@|==|~=|>=)(?P<versao>v?\d+(?:\.\d+){0,3}(?:[-+][0-9A-Za-z.-]+)?)$"
)
_SEGREDO_RE = re.compile(
    r"(api[_-]?key|token|secret|senha|password|credential|authorization|bearer|private[_-]?key)",
    re.IGNORECASE,
)
# Valor com cara de segredo solto num argumento: longo, sem espaço, misto.
_VALOR_SUSPEITO_RE = re.compile(r"^[A-Za-z0-9_\-]{24,}$")


def _texto_instrucao(valor: object) -> bool:
    return isinstance(valor, str) and sanitize_text(valor) != valor


def parse_versao(versao: str) -> tuple[int, ...] | None:
    """Versão em tupla comparável; None se fora do formato."""
    if not isinstance(versao, str) or not _VERSAO_RE.match(versao.strip()):
        return None
    nucleo = versao.strip().lstrip("v").split("-")[0].split("+")[0]
    partes = [int(p) for p in nucleo.split(".")]
    return tuple(partes + [0] * (4 - len(partes)))


def comparar_versoes(a: str, b: str) -> int | None:
    """-1, 0 ou 1; None se alguma versão é inválida."""
    pa, pb = parse_versao(a), parse_versao(b)
    if pa is None or pb is None:
        return None
    return (pa > pb) - (pa < pb)


def normalizar_nome(nome: str) -> str:
    """Nome comparável: minúsculo, '_' vira '-', sem escopo npm."""
    texto = nome.strip().lower().replace("_", "-").replace(" ", "-")
    if texto.startswith("@") and "/" in texto:
        texto = texto.split("/", 1)[1]
    return texto


def validar_snapshot(dados: dict) -> list[str]:
    problemas: list[str] = []
    if not isinstance(dados, dict):
        return ["snapshot não é objeto"]
    extras = set(dados) - CAMPOS_TOPO
    if extras:
        problemas.append(f"campo extra no snapshot: {sorted(extras)}")
    for chave in ("versao", "gerado_em", "validade_ate", "fonte_nome", "fonte_data"):
        if not dados.get(chave):
            problemas.append(f"{chave} ausente")
        elif _texto_instrucao(dados.get(chave)):
            problemas.append(f"texto-instrução proibido em {chave}")
    for chave in ("gerado_em", "validade_ate", "fonte_data"):
        try:
            date.fromisoformat(str(dados.get(chave)))
        except ValueError:
            problemas.append(f"{chave} não é data ISO: {dados.get(chave)!r}")
    if dados.get("gerado_em") and dados.get("validade_ate"):
        try:
            if date.fromisoformat(dados["validade_ate"]) < date.fromisoformat(dados["gerado_em"]):
                problemas.append("validade_ate anterior a gerado_em")
        except ValueError:
            pass
    servidores = dados.get("servidores") or []
    if not servidores:
        problemas.append("base sem servidores")
    nomes: set[str] = set()
    for registro in servidores:
        if not isinstance(registro, dict) or set(registro) - CAMPOS_SERVIDOR:
            extras_s = sorted(set(registro) - CAMPOS_SERVIDOR) if isinstance(registro, dict) else registro
            problemas.append(f"campo extra em servidor: {extras_s!r}")
            continue
        nome = normalizar_nome(str(registro.get("nome", "")))
        if not nome or nome in nomes:
            problemas.append(f"servidor sem nome ou duplicado: {registro.get('nome')!r}")
        nomes.add(nome)
        for chave in ("severidade", "tipo_falha", "explicacao_simples", "observacao"):
            if not registro.get(chave):
                problemas.append(f"{registro.get('nome')}: {chave} ausente")
            elif _texto_instrucao(registro.get(chave)):
                problemas.append(f"texto-instrução proibido em servidor.{chave}")
        corrigida, recomendada = registro.get("versao_corrigida"), registro.get("versao_recomendada")
        if corrigida is not None and parse_versao(str(corrigida)) is None:
            problemas.append(f"{registro.get('nome')}: versao_corrigida inválida")
        if recomendada is not None and parse_versao(str(recomendada)) is None:
            problemas.append(f"{registro.get('nome')}: versao_recomendada inválida")
        if corrigida and recomendada and (comparar_versoes(str(recomendada), str(corrigida)) or 0) < 0:
            problemas.append(f"{registro.get('nome')}: recomendada abaixo da corrigida")
        try:
            date.fromisoformat(str(registro.get("fonte_data")))
        except ValueError:
            problemas.append(f"{registro.get('nome')}: fonte_data não é data ISO")
    ids: set[str] = set()
    for advisory in dados.get("advisories") or []:
        if not isinstance(advisory, dict) or set(advisory) - CAMPOS_ADVISORY:
            extras_a = sorted(set(advisory) - CAMPOS_ADVISORY) if isinstance(advisory, dict) else advisory
            problemas.append(f"campo extra em advisory: {extras_a!r}")
            continue
        if advisory.get("id") in ids or not advisory.get("id"):
            problemas.append(f"advisory sem id ou duplicado: {advisory.get('id')!r}")
        ids.add(str(advisory.get("id")))
        for chave in ("servidor", "severidade", "tipo_falha", "explicacao_simples", "observacao"):
            if not advisory.get(chave):
                problemas.append(f"{advisory.get('id')}: {chave} ausente")
            elif _texto_instrucao(advisory.get(chave)):
                problemas.append(f"texto-instrução proibido em advisory.{chave}")
        if advisory.get("versao_corrigida") is not None and parse_versao(str(advisory["versao_corrigida"])) is None:
            problemas.append(f"{advisory.get('id')}: versao_corrigida inválida")
        try:
            date.fromisoformat(str(advisory.get("data")))
        except ValueError:
            problemas.append(f"{advisory.get('id')}: data não é ISO")
    for release in dados.get("releases") or []:
        if not isinstance(release, dict) or set(release) - CAMPOS_RELEASE:
            problemas.append(f"campo extra em release: {release!r}")
            continue
        if parse_versao(str(release.get("versao", ""))) is None:
            problemas.append(f"release com versão inválida: {release.get('versao')!r}")
        if _texto_instrucao(release.get("resumo")):
            problemas.append("texto-instrução proibido em release.resumo")
    # Invariante da fonte registrada: dezembro/2026 do MCP.
    por_nome = {normalizar_nome(str(s.get("nome", ""))): s for s in servidores if isinstance(s, dict)}
    git = por_nome.get("mcp-server-git", {})
    if git.get("versao_corrigida") != "2.7.0" or git.get("versao_recomendada") != "2.8.0":
        problemas.append(
            "INVARIANTE: mcp-server-git deve registrar corrigida 2.7.0 e recomendada 2.8.0 (fonte 15/12/2026)"
        )
    for esperado in ("CVE-2026-143959", "MAL-2026-21794"):
        achado = next(
            (a for a in dados.get("advisories") or [] if isinstance(a, dict) and a.get("id") == esperado), None
        )
        if achado is None:
            problemas.append(f"INVARIANTE: advisory {esperado} ausente da base")
        elif achado.get("versao_corrigida") is not None:
            problemas.append(f"INVARIANTE: {esperado} sem versão corrigida na fonte — não inventar")
    return problemas


class SnapshotStore:
    """Carrega e valida a base uma única vez; leitura somente."""

    def __init__(self, caminho: Path | None = None) -> None:
        self.dados = json.loads((caminho or _DATA).read_text(encoding="utf-8"))
        problemas = validar_snapshot(self.dados)
        if problemas:
            raise ValueError("base inválida: " + "; ".join(problemas))
        self._indice: dict[str, dict] = {}
        for registro in self.dados["servidores"]:
            self._indice[normalizar_nome(registro["nome"])] = registro
            for alias in registro.get("aliases", []):
                self._indice[normalizar_nome(alias)] = registro

    def buscar(self, nome: str) -> dict | None:
        registro = self._indice.get(normalizar_nome(nome))
        return dict(registro) if registro else None

    def vencida(self, hoje: date | None = None) -> bool:
        return (hoje or date.today()) > date.fromisoformat(self.dados["validade_ate"])

    def info(self, hoje: date | None = None) -> dict:
        return {
            "versao": self.dados["versao"],
            "gerado_em": self.dados["gerado_em"],
            "validade_ate": self.dados["validade_ate"],
            "base_vencida": self.vencida(hoje),
            "total_servidores": len(self.dados["servidores"]),
            "total_advisories": len(self.dados["advisories"]),
            "releases": self.dados["releases"],
            "invariante": (
                "A base só afirma o que a fonte registra; servidor, advisory ou versão que a fonte não "
                "informa fica null e declarado — nunca inventado."
            ),
        }


def resumir_servidor(registro: dict) -> dict:
    # Whitelist explícita: nunca espalhar o registro cru do snapshot.
    return {k: registro[k] for k in sorted(CAMPOS_SERVIDOR) if k in registro}


def veredito(registro: dict | None, versao_instalada: str | None) -> dict:
    """Instalado × seguro, sem inventar: desconhecido é desconhecido."""
    if registro is None:
        return {
            "veredito": "desconhecido",
            "selo_versao_segura": False,
            "explicacao": (
                "Este servidor não está na base versionada. Ausência na base não é garantia de segurança: "
                "confira a origem do pacote e os advisories oficiais antes de instalar."
            ),
        }
    corrigida = registro.get("versao_corrigida")
    recomendada = registro.get("versao_recomendada") or corrigida
    base = {"versao_corrigida": corrigida, "versao_recomendada": recomendada, "severidade": registro["severidade"]}
    if corrigida is None:
        return {
            **base,
            "veredito": "sem_versao_corrigida_conhecida",
            "selo_versao_segura": False,
            "explicacao": (
                "A fonte não informa versão corrigida para este registro; "
                "não trate nenhuma versão como segura por esta base."
            ),
        }
    if versao_instalada is None:
        return {
            **base,
            "veredito": "versao_instalada_nao_identificada",
            "selo_versao_segura": False,
            "explicacao": (
                f"Não deu para identificar a versão instalada; a corrigida é {corrigida} "
                f"e a recomendada é {recomendada}. Fixe a versão na configuração para poder conferir."
            ),
        }
    if parse_versao(versao_instalada) is None:
        return {
            **base,
            "veredito": "versao_invalida",
            "selo_versao_segura": False,
            "explicacao": (
                f"A versão instalada informada não tem formato reconhecível; "
                f"a corrigida é {corrigida} e a recomendada é {recomendada}."
            ),
        }
    if (comparar_versoes(versao_instalada, corrigida) or 0) < 0:
        return {
            **base,
            "veredito": "vulneravel",
            "selo_versao_segura": False,
            "explicacao": (
                f"Instalada {versao_instalada} está abaixo da corrigida {corrigida} "
                f"({registro['tipo_falha']}). Atualize para {recomendada} antes de usar."
            ),
        }
    if recomendada and (comparar_versoes(versao_instalada, recomendada) or 0) < 0:
        return {
            **base,
            "veredito": "corrigida_mas_atualizar",
            "selo_versao_segura": False,
            "explicacao": (
                f"Instalada {versao_instalada} já passou da correção {corrigida}, mas a release "
                f"seguinte completou correções abertas: suba para {recomendada}."
            ),
        }
    return {
        **base,
        "veredito": "segura",
        "selo_versao_segura": True,
        "explicacao": (
            f"Instalada {versao_instalada} está na versão recomendada {recomendada} ou acima, segundo esta base."
        ),
    }


def _redigir_argumento(arg: str) -> str:
    """Argumento seguro para ecoar: segredo nunca volta na resposta."""
    if "=" in arg:
        chave, _, _valor = arg.partition("=")
        if _SEGREDO_RE.search(chave):
            return f"{chave}=[redigido]"
    if _SEGREDO_RE.search(arg) and not arg.startswith("-"):
        return "[redigido]"
    if _VALOR_SUSPEITO_RE.match(arg) and any(c.isdigit() for c in arg) and any(c.isalpha() for c in arg):
        return "[redigido]"
    return arg[:120]


def _extrair_pacote_versao(entrada: dict) -> tuple[str | None, str | None]:
    """Pacote e versão fixada nos args (npx/uvx/pipx), sem executar nada."""
    args = entrada.get("args")
    if not isinstance(args, list):
        return None, None
    # Caminho local nunca é pacote nem é ecoado (pode conter o nome do usuário).
    candidatos = [
        a
        for a in args
        if isinstance(a, str) and not a.startswith(("-", "/", "~")) and "\\" not in a and not a.endswith((".py", ".js"))
    ]
    for arg in candidatos:
        achado = _PACOTE_VERSAO_RE.match(arg.strip())
        if achado:
            return achado.group("pacote"), achado.group("versao").lstrip("v")
    for arg in candidatos:
        if re.match(r"^@?[A-Za-z0-9][A-Za-z0-9._/-]*$", arg) and ("/" in arg or "-" in arg or "_" in arg):
            return arg, None
    return None, None


def conferir_config(store: SnapshotStore, config_json: str) -> dict:
    """Conferência em lote da configuração do agente, só local e redigida.

    Aceita o formato comum {"mcpServers": {...}} (ou {"servers": {...}}).
    Nunca executa comando, nunca acessa URL, nunca devolve valor de
    variável de ambiente nem argumento com cara de segredo.
    """
    try:
        config = json.loads(config_json)
    except json.JSONDecodeError as e:
        return {"erro_config": f"JSON inválido na posição {e.pos}: confira a configuração e tente de novo."}
    if not isinstance(config, dict):
        return {"erro_config": "A configuração deve ser um objeto JSON com a chave mcpServers."}
    servidores = config.get("mcpServers") or config.get("servers")
    if not isinstance(servidores, dict) or not servidores:
        return {"erro_config": "Nenhum servidor encontrado: esperado objeto em mcpServers (ou servers)."}
    if len(servidores) > MAX_SERVIDORES_CONFIG:
        return {"erro_config": f"Configuração com mais de {MAX_SERVIDORES_CONFIG} servidores: divida a conferência."}
    linhas = []
    for chave, entrada in servidores.items():
        if not isinstance(entrada, dict):
            linhas.append(
                {"nome_config": str(chave)[:120], "veredito": "entrada_invalida", "selo_versao_segura": False}
            )
            continue
        pacote, versao_fixada = _extrair_pacote_versao(entrada)
        nome_busca = pacote or str(chave)
        registro = store.buscar(nome_busca) or store.buscar(str(chave))
        resultado = veredito(registro, versao_fixada)
        comando = entrada.get("command")
        env = entrada.get("env")
        url = entrada.get("url")
        linha = {
            "nome_config": str(chave)[:120],
            "pacote": pacote,
            "versao_instalada": versao_fixada,
            "comando": Path(str(comando)).name[:60] if isinstance(comando, str) else None,
            "argumentos_redigidos": [_redigir_argumento(a) for a in entrada.get("args", []) if isinstance(a, str)][:20]
            if isinstance(entrada.get("args"), list)
            else [],
            "variaveis_ambiente": sorted(str(k)[:60] for k in env)[:30] if isinstance(env, dict) else [],
            "url_host": urlsplit(str(url)).hostname if isinstance(url, str) else None,
            **resultado,
        }
        if registro is not None:
            linha["servidor_base"] = registro["nome"]
            linha["tipo_falha"] = registro["tipo_falha"]
        linhas.append(linha)
    resumo = {
        "total": len(linhas),
        "seguras": sum(1 for linha in linhas if linha.get("selo_versao_segura")),
        "vulneraveis": sum(1 for linha in linhas if linha.get("veredito") == "vulneravel"),
        "atualizar": sum(1 for linha in linhas if linha.get("veredito") == "corrigida_mas_atualizar"),
        "desconhecidos": sum(1 for linha in linhas if linha.get("veredito") in {"desconhecido", "entrada_invalida"}),
        "sem_versao_identificada": sum(
            1 for linha in linhas if linha.get("veredito") == "versao_instalada_nao_identificada"
        ),
    }
    return {
        "resumo": resumo,
        "servidores": linhas,
        "privacidade": (
            "Conferência só local: nenhum comando foi executado, nenhuma URL foi acessada e nenhum valor de "
            "variável de ambiente ou segredo é devolvido — só nomes de chaves e argumentos redigidos."
        ),
    }


def cortar_resposta(texto: str, limite: int = MAX_RESPOSTA) -> str:
    """Teto de resposta (M3): nunca devolve payload sem limite."""
    if len(texto) <= limite:
        return texto
    return texto[:limite] + "\n[resposta cortada no teto de tamanho]"
