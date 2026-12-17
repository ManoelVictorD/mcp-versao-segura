#!/usr/bin/env python3
"""Regressão visual da demo nos 3 viewports (A94/A96).

Captura desktop 1440×900, tablet 768×1024 e mobile 390×844 com
Playwright e compara com as baselines versionadas em
tests/visual-baselines/ (diff de pixels com Pillow, tolerância
registrada). Baseline só muda com revisão visual olhada:
  python scripts/visual_regression.py --atualizar-baselines
Sem a flag, divergência acima da tolerância reprova.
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
from io import BytesIO
from pathlib import Path

VIEWPORTS = {"desktop": (1440, 900), "tablet": (768, 1024), "mobile": (390, 844)}
MAX_DIFF_RATIO = 0.02  # 2% dos pixels; fonte/render entre ambientes varia pouco


def _porta_livre() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def _diff_ratio(atual: bytes, baseline: bytes) -> float:
    from PIL import Image, ImageChops

    img_atual = Image.open(BytesIO(atual)).convert("RGB")
    img_base = Image.open(BytesIO(baseline)).convert("RGB")
    if img_atual.size != img_base.size:
        return 1.0
    diff = ImageChops.difference(img_atual, img_base).convert("L")
    histograma = diff.histogram()
    diferentes = sum(histograma[25:])  # ignora ruído de antialiasing leve
    return diferentes / (img_atual.size[0] * img_atual.size[1])


def main() -> int:
    parser = argparse.ArgumentParser(description="Regressão visual 3 viewports.")
    parser.add_argument("--atualizar-baselines", action="store_true")
    args = parser.parse_args()
    raiz = Path(__file__).resolve().parent.parent
    baselines = raiz / "tests" / "visual-baselines"
    baselines.mkdir(parents=True, exist_ok=True)
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        print("Playwright não instalado.", file=sys.stderr)
        return 1
    porta = _porta_livre()
    handler = partial(http.server.SimpleHTTPRequestHandler, directory=str(raiz / "docs"))
    servidor = socketserver.TCPServer(("127.0.0.1", porta), handler)
    threading.Thread(target=servidor.serve_forever, daemon=True).start()
    falhas = []
    try:
        executavel = os.environ.get("CHROMIUM_EXECUTABLE")
        with sync_playwright() as p:
            kwargs = {"executable_path": executavel} if executavel else {}
            navegador = p.chromium.launch(**kwargs)
            for nome, (largura, altura) in VIEWPORTS.items():
                pagina = navegador.new_page(viewport={"width": largura, "height": altura})
                pagina.goto(f"http://127.0.0.1:{porta}/", wait_until="networkidle")
                pagina.wait_for_timeout(700)
                captura = pagina.screenshot()
                destino = baselines / f"{nome}.png"
                if args.atualizar_baselines:
                    destino.write_bytes(captura)
                    print(f"baseline atualizada: {nome} {largura}x{altura}")
                elif not destino.exists():
                    falhas.append(f"{nome}: baseline ausente")
                else:
                    ratio = _diff_ratio(captura, destino.read_bytes())
                    print(f"{nome} {largura}x{altura}: diff {ratio:.4%} (teto {MAX_DIFF_RATIO:.0%})")
                    if ratio > MAX_DIFF_RATIO:
                        falhas.append(f"{nome}: diff {ratio:.2%} acima do teto")
                pagina.close()
            navegador.close()
    finally:
        servidor.shutdown()
    if falhas:
        print("REGRESSÃO VISUAL REPROVADA: " + "; ".join(falhas))
        return 1
    print("Regressão visual OK nos 3 viewports.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
