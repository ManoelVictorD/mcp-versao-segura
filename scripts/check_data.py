#!/usr/bin/env python3
"""Valida a base (esquema fechado, fonte, validade, invariante, meta)."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from mcp_versao_segura.snapshot import validar_snapshot  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description="Valida a base do mcp-versao-segura.")
    parser.add_argument("--data-dir", default="data")
    args = parser.parse_args()
    data_dir = Path(args.data_dir)
    try:
        dados = json.loads((data_dir / "snapshot.json").read_text(encoding="utf-8"))
        meta = json.loads((data_dir / "snapshot.meta.json").read_text(encoding="utf-8"))
    except (FileNotFoundError, json.JSONDecodeError) as e:
        print(f"ERRO: {e}")
        return 1
    problemas = validar_snapshot(dados)
    if meta.get("versao") != dados.get("versao"):
        problemas.append("versão divergente entre snapshot e meta")
    if meta.get("validade_ate") != dados.get("validade_ate"):
        problemas.append("validade divergente entre snapshot e meta")
    if meta.get("total_servidores") != len(dados.get("servidores", [])):
        problemas.append("meta.total_servidores diverge")
    if meta.get("total_advisories") != len(dados.get("advisories", [])):
        problemas.append("meta.total_advisories diverge")
    if problemas:
        print(f"base INVÁLIDA ({len(problemas)} problema(s)):")
        for problema in problemas:
            print(f"  - {problema}")
        return 1
    print(
        f"base OK: versão {dados['versao']}, {len(dados['servidores'])} servidores, "
        f"{len(dados['advisories'])} advisories, válida até {dados['validade_ate']}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
