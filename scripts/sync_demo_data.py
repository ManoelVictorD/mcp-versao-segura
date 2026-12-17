#!/usr/bin/env python3
"""Sincroniza a base com a demo do Pages (data/ -> docs/data/).

Uso: python scripts/sync_demo_data.py [--check]
--check só verifica (CI): a demo nunca serve dado diferente do servidor.
"""

from __future__ import annotations

import argparse
import shutil
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser(description="Sincroniza a base com a demo.")
    parser.add_argument("--check", action="store_true", help="Só verifica, sem copiar.")
    args = parser.parse_args()
    raiz = Path(__file__).resolve().parent.parent
    origem = raiz / "data" / "snapshot.json"
    destino = raiz / "docs" / "data" / "snapshot.json"
    if args.check:
        if not destino.exists():
            print("ERRO: docs/data/snapshot.json não existe — rode scripts/sync_demo_data.py")
            return 1
        if origem.read_bytes() != destino.read_bytes():
            print("ERRO: docs/data/snapshot.json divergente de data/snapshot.json — rode scripts/sync_demo_data.py")
            return 1
        print("demo em sincronia com a base")
        return 0
    destino.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(origem, destino)
    print(f"copiado: {origem} -> {destino}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
