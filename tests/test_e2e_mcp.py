"""E2E MCP real — handshake com cliente oficial do SDK, stdio + Streamable HTTP."""

from __future__ import annotations

import json
import os
import socket
import subprocess
import sys
import time
from pathlib import Path

import pytest
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from mcp.client.streamable_http import streamable_http_client

REPO = Path(__file__).resolve().parent.parent
ENV = {**os.environ, "PYTHONPATH": str(REPO / "src") + os.pathsep + os.environ.get("PYTHONPATH", "")}
FERRAMENTAS = {
    "versao_segura_consultar",
    "versao_segura_conferir_instalado",
    "versao_segura_conferir_config",
    "versao_segura_listar",
    "versao_segura_advisories",
    "versao_segura_base_info",
}


def _texto(result) -> str:
    return "\n".join(b.text for b in result.content if b.type == "text")


def _json(result) -> dict:
    texto = _texto(result)
    assert texto.startswith("[DADOS DE VERSÃO SEGURA MCP")
    return json.loads(texto.split("\n", 1)[1])


@pytest.mark.asyncio
async def test_e2e_stdio():
    params = StdioServerParameters(
        command=sys.executable, args=["-m", "mcp_versao_segura", "--transport", "stdio"], env=ENV
    )
    async with stdio_client(params) as (leitura, escrita):
        async with ClientSession(leitura, escrita) as sessao:
            await sessao.initialize()
            lista = await sessao.list_tools()
            assert {t.name for t in lista.tools} == FERRAMENTAS
            for tool in lista.tools:
                props = set((tool.input_schema or {}).get("properties", {}))
                assert not props & {"cnpj", "cpf", "empresa", "matricula", "senha", "comando", "url"}
            dados = _json(await sessao.call_tool("versao_segura_base_info", {}))
            assert dados["versao"] == "2026.12.17"
            dados = _json(await sessao.call_tool("versao_segura_consultar", {"nome": "mcp-server-git"}))
            assert dados["servidor"]["versao_recomendada"] == "2.8.0"
            dados = _json(
                await sessao.call_tool(
                    "versao_segura_conferir_instalado",
                    {"nome": "mcp-server-git", "versao_instalada": "2.6.0"},
                )
            )
            assert dados["veredito"] == "vulneravel"
            resultado = await sessao.call_tool("versao_segura_consultar", {"nome": "nome; rm -rf /"})
            assert "Argumentos inválidos" in _texto(resultado)


@pytest.mark.asyncio
async def test_e2e_streamable_http():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        porta = s.getsockname()[1]
    proc = subprocess.Popen(  # noqa: S603 — comando fixo, sem entrada externa
        [sys.executable, "-m", "mcp_versao_segura", "--transport", "streamable-http", "--port", str(porta)],
        cwd=REPO,
        env=ENV,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    try:
        for _ in range(150):
            try:
                with socket.create_connection(("127.0.0.1", porta), timeout=1):
                    break
            except OSError:
                time.sleep(0.2)
        else:
            pytest.fail("servidor streamable-http não subiu")
        async with streamable_http_client(f"http://127.0.0.1:{porta}/mcp") as (leitura, escrita):
            async with ClientSession(leitura, escrita) as sessao:
                await sessao.initialize()
                assert {t.name for t in (await sessao.list_tools()).tools} == FERRAMENTAS
                dados = _json(await sessao.call_tool("versao_segura_advisories", {}))
                assert {a["id"] for a in dados["advisories"]} == {"CVE-2026-143959", "MAL-2026-21794"}
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=10)
        except subprocess.TimeoutExpired:
            proc.kill()
