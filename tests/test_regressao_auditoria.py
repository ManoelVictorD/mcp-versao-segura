"""Regressão: registro das tools no SDK, CLI e trava de transporte."""

from __future__ import annotations

import json

import pytest

from mcp_versao_segura import server
from mcp_versao_segura.__main__ import main
from mcp_versao_segura.rate_limit import LIMITER


@pytest.fixture(autouse=True)
def _limpar_rate_limit():
    LIMITER.reset()
    yield
    LIMITER.reset()


def _json(texto: str) -> dict:
    return json.loads(texto.split("\n", 1)[1])


def test_tools_registradas_via_sdk():
    assert _json(server.versao_segura_consultar("mcp-server-git"))["encontrado"] is True
    assert _json(server.versao_segura_conferir_instalado("mcp-server-git", "2.8.0"))["veredito"] == "segura"
    config = json.dumps({"mcpServers": {"git": {"command": "uvx", "args": ["mcp-server-git==2.6.0"]}}})
    assert _json(server.versao_segura_conferir_config(config))["resumo"]["vulneraveis"] == 1
    assert _json(server.versao_segura_listar())["servidores"]
    assert _json(server.versao_segura_advisories())["advisories"]
    assert _json(server.versao_segura_base_info())["versao"] == "2026.12.17"
    assert "Argumentos inválidos" in server.versao_segura_consultar("nome; rm")
    assert "Argumentos inválidos" in server.versao_segura_advisories("gravíssima")


def test_cli_versao_e_erros(capsys):
    assert main(["--version"]) == 0
    assert "mcp-versao-segura 1.0.0" in capsys.readouterr().out
    assert main(["--transport", "sse", "--host", "0.0.0.0"]) == 2  # noqa: S104 — host recusado é o teste
    assert main(["--port", "70000"]) == 2
    assert main(["--port", "0"]) == 2


def test_run_fail_closed_fora_de_loopback():
    with pytest.raises(ValueError, match="loopback"):
        server.run(transport="streamable-http", host="0.0.0.0", port=8000)  # noqa: S104
    with pytest.raises(ValueError, match="Transporte desconhecido"):
        server.run(transport="carrier-pigeon")


def test_scrollable_region_focusable_tabela_wrap_focavel():
    """Regressao 2026-12-19 (AUD-04): axe serious scrollable-region-focusable
    no mobile. A regiao rolavel da tabela precisa ser focavel por teclado,
    com nome acessivel, para quem nao usa mouse conseguir rolar."""
    from pathlib import Path

    html = (Path(__file__).resolve().parent.parent / "docs" / "index.html").read_text(
        encoding="utf-8"
    )
    assert 'class="tabela-wrap" tabindex="0" role="region" aria-label=' in html
