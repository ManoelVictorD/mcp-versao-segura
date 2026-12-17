"""Implementações das tools MCP (lógica pura, sem acoplamento ao protocolo).

Validação (M1) chega pronta; aqui valem rate limit (M2), teto de
resposta (M3) e saída marcada como dado/sanitizada (M4). Toda resposta
carrega fonte, data, validade e versão da base. Nenhuma tool executa
comando, acessa rede ou devolve segredo da configuração conferida.
"""

from __future__ import annotations

import json

from .rate_limit import LIMITER, RateLimitError
from .sanitize import sanitize_text, sanitize_value, wrap_dados
from .snapshot import SnapshotStore, conferir_config, cortar_resposta, resumir_servidor, veredito
from .validation import AdvisoriesArgs, ConferirArgs, ConfigArgs, ConsultarArgs

_STORE: SnapshotStore | None = None
AVISO = (
    "Base versionada com data e validade: só afirma o que a fonte registra. Servidor fora da base não é "
    "servidor seguro, e versão corrigida que a fonte não informa nunca é inventada. Confira advisories "
    "oficiais antes de instalar servidor MCP — ele roda com as suas credenciais."
)


def get_store() -> SnapshotStore:
    global _STORE
    if _STORE is None:
        _STORE = SnapshotStore()
    return _STORE


def _fonte() -> dict:
    dados = get_store().dados
    return {
        "fonte_nome": dados["fonte_nome"],
        "fonte_data": dados["fonte_data"],
        "fonte_url": dados.get("fonte_url"),
        "fonte_tipo": dados.get("fonte_tipo"),
        "validade_ate": dados["validade_ate"],
        "base_vencida": get_store().vencida(),
    }


def _erro(tool: str, mensagem: str) -> str:
    payload = {"tool": tool, "erro": sanitize_text(mensagem), **_fonte()}
    return wrap_dados(json.dumps(sanitize_value(payload), ensure_ascii=False, indent=2))


def _ok(tool: str, payload: dict) -> str:
    store = get_store()
    texto = json.dumps(
        sanitize_value({"tool": tool, "versao_base": store.dados["versao"], **_fonte(), "aviso": AVISO, **payload}),
        ensure_ascii=False,
        indent=2,
    )
    return wrap_dados(cortar_resposta(sanitize_text(texto)))


def _gate(tool: str) -> str | None:
    try:
        LIMITER.check(tool)
    except RateLimitError as e:
        return _erro(tool, str(e))
    return None


def versao_segura_consultar(args: ConsultarArgs) -> str:
    if erro := _gate("versao_segura_consultar"):
        return erro
    registro = get_store().buscar(args.nome)
    if registro is None:
        return _ok(
            "versao_segura_consultar",
            {"nome_consultado": args.nome, "encontrado": False, **veredito(None, None)},
        )
    return _ok(
        "versao_segura_consultar",
        {"nome_consultado": args.nome, "encontrado": True, "servidor": resumir_servidor(registro)},
    )


def versao_segura_conferir_instalado(args: ConferirArgs) -> str:
    if erro := _gate("versao_segura_conferir_instalado"):
        return erro
    registro = get_store().buscar(args.nome)
    resultado = veredito(registro, args.versao_instalada)
    payload = {"nome_consultado": args.nome, "versao_instalada": args.versao_instalada, **resultado}
    if registro is not None:
        payload["servidor"] = resumir_servidor(registro)
    return _ok("versao_segura_conferir_instalado", payload)


def versao_segura_conferir_config(args: ConfigArgs) -> str:
    if erro := _gate("versao_segura_conferir_config"):
        return erro
    resultado = conferir_config(get_store(), args.config_json)
    if "erro_config" in resultado:
        return _erro("versao_segura_conferir_config", resultado["erro_config"])
    return _ok("versao_segura_conferir_config", resultado)


def versao_segura_listar() -> str:
    if erro := _gate("versao_segura_listar"):
        return erro
    store = get_store()
    return _ok(
        "versao_segura_listar",
        {
            "servidores": [resumir_servidor(s) for s in store.dados["servidores"]],
            "releases": store.dados["releases"],
        },
    )


def versao_segura_advisories(args: AdvisoriesArgs) -> str:
    if erro := _gate("versao_segura_advisories"):
        return erro
    advisories = get_store().dados["advisories"]
    if args.severidade != "todas":
        advisories = [a for a in advisories if args.severidade in a["severidade"].lower()]
    return _ok("versao_segura_advisories", {"severidade_filtro": args.severidade, "advisories": advisories})


def versao_segura_base_info() -> str:
    if erro := _gate("versao_segura_base_info"):
        return erro
    return _ok("versao_segura_base_info", get_store().info())
