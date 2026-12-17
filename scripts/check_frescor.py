#!/usr/bin/env python3
"""Frescor da base: validade vencida falha (workflow agendado + teste).

A base de advisories envelhece rápido: validade_ate é o prazo para
re-curar nas fontes. Vencida, a demo e as tools declaram base_vencida
e este script reprova até a base ser atualizada com fonte nova.
"""

from __future__ import annotations

import json
import sys
from datetime import date
from pathlib import Path


def main() -> int:
    dados = json.loads(Path("data/snapshot.json").read_text(encoding="utf-8"))
    hoje = date.today()
    validade = date.fromisoformat(dados["validade_ate"])
    print(f"versao={dados['versao']} gerado_em={dados['gerado_em']} validade_ate={validade} hoje={hoje}")
    if hoje > validade:
        print("FRESCOR VENCIDO: re-curar a base nas fontes oficiais e versionar.")
        return 1
    print(f"OK: base dentro da validade ({(validade - hoje).days} dia(s) restantes).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
