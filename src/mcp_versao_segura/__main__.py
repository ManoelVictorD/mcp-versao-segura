"""Ponto de entrada do servidor MCP mcp-versao-segura.

Uso:
    python -m mcp_versao_segura                          # stdio (padrão)
    python -m mcp_versao_segura --transport sse --port 8000
    python -m mcp_versao_segura --transport streamable-http --port 8000
"""

from __future__ import annotations

import argparse
import sys


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="mcp-versao-segura",
        description="Servidor MCP de versão segura: qual versão de servidor MCP já está corrigida.",
    )
    parser.add_argument("--transport", choices=["stdio", "sse", "streamable-http"], default="stdio")
    parser.add_argument("--host", default="127.0.0.1", help="Host para sse/streamable-http (padrão: 127.0.0.1).")
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--version", action="store_true", help="Mostra a versão e sai.")
    args = parser.parse_args(argv)
    if args.version:
        from . import __version__

        print(f"mcp-versao-segura {__version__}")
        return 0
    if args.transport != "stdio" and args.host not in ("127.0.0.1", "localhost", "::1"):
        print(
            "ERRO: o transporte HTTP/SSE só escuta em localhost por padrão. "
            "Expor na rede exige proxy com autenticação (ver README.md).",
            file=sys.stderr,
        )
        return 2
    if not 1 <= args.port <= 65535:
        print("ERRO: porta fora da faixa 1–65535.", file=sys.stderr)
        return 2
    from .server import run

    run(transport=args.transport, host=args.host, port=args.port)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
