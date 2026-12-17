"""Tools: consulta, instalado × seguro, config em lote, advisories, base."""

from __future__ import annotations

import json

import pytest

from mcp_versao_segura import tools as t
from mcp_versao_segura.rate_limit import LIMITER
from mcp_versao_segura.snapshot import SnapshotStore, comparar_versoes, conferir_config, parse_versao, veredito
from mcp_versao_segura.validation import AdvisoriesArgs, ConferirArgs, ConfigArgs, ConsultarArgs


@pytest.fixture(autouse=True)
def _limpar_rate_limit():
    LIMITER.reset()
    yield
    LIMITER.reset()


def _json(texto: str) -> dict:
    assert texto.startswith("[DADOS DE VERSÃO SEGURA MCP")
    return json.loads(texto.split("\n", 1)[1])


def test_consultar_mcp_server_git():
    dados = _json(t.versao_segura_consultar(ConsultarArgs(nome="mcp-server-git")))
    assert dados["encontrado"] is True
    servidor = dados["servidor"]
    assert servidor["versao_corrigida"] == "2.7.0"
    assert servidor["versao_recomendada"] == "2.8.0"
    assert servidor["severidade"] == "crítica"
    assert "execução de comando" in servidor["tipo_falha"]
    assert dados["fonte_data"] == "2026-12-17"
    assert dados["fonte_tipo"] == "primaria"
    assert dados["fonte_url"].startswith("https://github.com/modelcontextprotocol/servers/releases/")
    assert dados["validade_ate"] == "2027-01-16"
    assert dados["versao_base"] == "2026.12.17"


@pytest.mark.parametrize("nome", ["MCP_SERVER_GIT", "git", "mcp", "projeto MCP".replace(" ", "-")])
def test_consultar_aliases(nome):
    dados = _json(t.versao_segura_consultar(ConsultarArgs(nome=nome)))
    assert dados["encontrado"] is True


def test_consultar_desconhecido_nao_e_seguro():
    dados = _json(t.versao_segura_consultar(ConsultarArgs(nome="servidor-que-nao-existe")))
    assert dados["encontrado"] is False
    assert dados["veredito"] == "desconhecido"
    assert dados["selo_versao_segura"] is False
    assert "não é garantia" in dados["explicacao"]


@pytest.mark.parametrize(
    ("versao", "esperado", "selo"),
    [
        ("2.6.9", "vulneravel", False),
        ("2.7.0", "corrigida_mas_atualizar", False),
        ("2.7.9", "corrigida_mas_atualizar", False),
        ("2.8.0", "segura", True),
        ("3.0.0", "segura", True),
        ("v2.8.0", "segura", True),
    ],
)
def test_conferir_instalado(versao, esperado, selo):
    dados = _json(t.versao_segura_conferir_instalado(ConferirArgs(nome="mcp-server-git", versao_instalada=versao)))
    assert dados["veredito"] == esperado
    assert dados["selo_versao_segura"] is selo


def test_listar_e_base_info():
    dados = _json(t.versao_segura_listar())
    assert {s["nome"] for s in dados["servidores"]} == {"mcp-server-git", "projeto MCP"}
    assert [r["versao"] for r in dados["releases"]] == ["2.7.0", "2.8.0"]
    info = _json(t.versao_segura_base_info())
    assert info["total_servidores"] == 2
    assert info["total_advisories"] == 2
    assert info["validade_ate"] == "2027-01-16"
    assert "nunca inventado" in info["invariante"]


def test_advisories_sem_versao_inventada():
    dados = _json(t.versao_segura_advisories(AdvisoriesArgs()))
    por_id = {a["id"]: a for a in dados["advisories"]}
    assert por_id["CVE-2026-143959"]["versao_corrigida"] is None
    assert por_id["CVE-2026-143959"]["data"] == "2026-12-03"
    assert "chave de API" in por_id["CVE-2026-143959"]["tipo_falha"]
    assert por_id["MAL-2026-21794"]["versao_corrigida"] is None
    filtrado = _json(t.versao_segura_advisories(AdvisoriesArgs(severidade="crítica")))
    assert filtrado["advisories"] == []


def test_conferir_config_em_lote_redigida():
    segredo = "sk-" + "x" * 40
    config = {
        "mcpServers": {
            "git": {
                "command": "uvx",
                "args": ["mcp-server-git==2.6.0", "--api-key=" + segredo],
                "env": {"GITHUB_TOKEN": segredo, "MODO": "leitura"},
            },
            "atualizado": {"command": "npx", "args": ["-y", "mcp-server-git@2.8.0"]},
            "desconhecido": {"command": "npx", "args": ["-y", "pacote-qualquer@1.0.0"]},
            "sem-versao": {"command": "uvx", "args": ["mcp-server-git"]},
        }
    }
    texto = t.versao_segura_conferir_config(ConfigArgs(config_json=json.dumps(config)))
    assert segredo not in texto
    dados = _json(texto)
    assert dados["resumo"] == {
        "total": 4,
        "seguras": 1,
        "vulneraveis": 1,
        "atualizar": 0,
        "desconhecidos": 1,
        "sem_versao_identificada": 1,
    }
    por_nome = {linha["nome_config"]: linha for linha in dados["servidores"]}
    assert por_nome["git"]["veredito"] == "vulneravel"
    assert por_nome["git"]["variaveis_ambiente"] == ["GITHUB_TOKEN", "MODO"]
    assert "[redigido]" in " ".join(por_nome["git"]["argumentos_redigidos"])
    assert por_nome["atualizado"]["selo_versao_segura"] is True
    assert "nenhum comando foi executado" in dados["privacidade"]


def test_conferir_config_url_so_host_e_uri_em_pedacos():
    # URI com userinfo montada em pedaços para não tripar o TruffleHog.
    url = "https://" + "usuario" + ":" + "senha-exemplo" + "@" + "exemplo.invalid" + "/mcp"
    config = {"mcpServers": {"remoto": {"url": url, "headers": {"Authorization": "Bearer abc"}}}}
    texto = t.versao_segura_conferir_config(ConfigArgs(config_json=json.dumps(config)))
    assert "senha-exemplo" not in texto
    assert "Bearer abc" not in texto
    dados = _json(texto)
    assert dados["servidores"][0]["url_host"] == "exemplo.invalid"


@pytest.mark.parametrize(
    "config",
    ["{invalido", "[]", "{}", '{"mcpServers": {}}', '{"mcpServers": {"x": 42}}'],
)
def test_conferir_config_invalida(config):
    resultado = conferir_config(SnapshotStore(), config)
    assert "erro_config" in resultado or resultado["servidores"][0]["veredito"] == "entrada_invalida"


def test_comparar_versoes():
    assert comparar_versoes("2.7.0", "2.8.0") == -1
    assert comparar_versoes("2.8", "2.8.0") == 0
    assert comparar_versoes("v3", "2.9.9") == 1
    assert comparar_versoes("banana", "2.8.0") is None
    # Regressão auditoria 17/12 (1.1): pré-release < release, nunca igual.
    assert parse_versao("2.8.0-beta.1") < parse_versao("2.8.0")
    assert comparar_versoes("2.8.0-beta.1", "2.8.0") == -1
    assert comparar_versoes("2.7.0-rc.1", "2.7.0") == -1
    assert parse_versao("") is None


def test_veredito_sem_versao_corrigida_e_invalida():
    registro = {
        "nome": "x",
        "versao_corrigida": None,
        "versao_recomendada": None,
        "severidade": "alta",
        "tipo_falha": "y",
    }
    assert veredito(registro, "1.0.0")["veredito"] == "sem_versao_corrigida_conhecida"
    registro["versao_corrigida"] = "2.0.0"
    assert veredito(registro, None)["veredito"] == "versao_instalada_nao_identificada"
    assert veredito(registro, "banana")["veredito"] == "versao_invalida"


def test_rate_limit():
    for _ in range(120):
        t.versao_segura_base_info()
    dados = _json(t.versao_segura_base_info())
    assert "Limite de 120" in dados["erro"]
