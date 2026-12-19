#!/usr/bin/env python3
"""Console silencioso da demo (A39) + interação real nos 3 viewports.

Sobe docs/ localmente, abre no Chromium headless (Playwright), interage
(inspeção, conferência de configuração, exemplo) em desktop, tablet e
mobile e lê TODAS as mensagens: qualquer console/pageerror/requestfailed
reprova. HTTP 200 não prova nada; a leitura real do console prova.
"""

from __future__ import annotations

import argparse
import http.server
import os
import socket
import socketserver
import sys
import threading
from functools import partial
from pathlib import Path

VIEWPORTS = [(1440, 900), (768, 1024), (390, 844)]


def _porta_livre() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def verificar(url: str) -> list[str]:
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        print(
            "Playwright não instalado: pip install playwright && playwright install chromium-headless-shell",
            file=sys.stderr,
        )
        return ["playwright-nao-instalado"]
    mensagens: list[str] = []
    executavel = os.environ.get("CHROMIUM_EXECUTABLE")
    with sync_playwright() as p:
        kwargs = {"executable_path": executavel} if executavel else {}
        navegador = p.chromium.launch(**kwargs)
        for largura, altura in VIEWPORTS:
            pagina = navegador.new_page(viewport={"width": largura, "height": altura})
            pagina.on("console", lambda m, mensagens=mensagens: mensagens.append(f"console.{m.type}: {m.text}"))
            pagina.on("pageerror", lambda e, mensagens=mensagens: mensagens.append(f"pageerror: {e}"))
            pagina.on(
                "requestfailed", lambda r, mensagens=mensagens: mensagens.append(f"requestfailed: {r.url} {r.failure}")
            )
            pagina.goto(url, wait_until="networkidle")
            pagina.wait_for_timeout(600)
            try:
                pagina.locator("#campo-versao").fill("2.8.0")
                pagina.locator("#btn-inspecionar").click()
                pagina.wait_for_timeout(300)
                if "versão segura" not in pagina.locator("#resultado").inner_text():
                    mensagens.append(f"interacao-sem-selo-{largura}")
                pagina.locator("#btn-exemplo").click()
                pagina.wait_for_timeout(300)
                pagina.locator("#campo-config").fill("{invalido")
                pagina.locator("#btn-conferir").click()
                pagina.wait_for_timeout(300)
                overflow = pagina.evaluate(
                    "() => document.documentElement.scrollWidth - document.documentElement.clientWidth"
                )
                if overflow > 1:
                    mensagens.append(f"overflow-horizontal-{largura}: {overflow}px")
            except Exception as e:  # noqa: BLE001 — interação falhou é achado, não silêncio
                mensagens.append(f"interacao-falhou-{largura}: {e}")
            pagina.close()
        navegador.close()
    return mensagens


def main() -> int:
    parser = argparse.ArgumentParser(description="Verifica o console da demo (A39).")
    parser.add_argument("--url", default=None)
    parser.add_argument("--serve", default="docs")
    args = parser.parse_args()
    servidor = None
    url = args.url
    if url is None:
        porta = _porta_livre()
        raiz = Path(__file__).resolve().parent.parent / args.serve
        handler = partial(http.server.SimpleHTTPRequestHandler, directory=str(raiz))
        servidor = socketserver.TCPServer(("127.0.0.1", porta), handler)
        threading.Thread(target=servidor.serve_forever, daemon=True).start()
        url = f"http://127.0.0.1:{porta}/"
    try:
        mensagens = verificar(url)
    finally:
        if servidor is not None:
            servidor.shutdown()
    if mensagens:
        print(f"CONSOLE NÃO SILENCIOSO ({len(mensagens)} mensagem(ns)) — A39 NÃO PASSA:")
        for mensagem in mensagens:
            print(f"  - {mensagem}")
        return 1
    print("Console totalmente silencioso nos 3 viewports (0 mensagens) — A39 PASSA.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
