#!/usr/bin/env python3
"""Fuzzing da validação, da sanitização e da conferência de config (A46).

Entrada hostil nunca derruba o servidor nem vaza segredo: nome/versão/
config arbitrários ou são aceitos dentro do formato ou rejeitados;
sanitize_text nunca levanta; config com segredo nunca ecoa o valor.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from mcp_versao_segura.sanitize import sanitize_text  # noqa: E402
from mcp_versao_segura.snapshot import SnapshotStore, conferir_config  # noqa: E402
from mcp_versao_segura.validation import ConferirArgs, ConfigArgs, ConsultarArgs  # noqa: E402

try:
    import atheris
except ImportError:  # pragma: no cover
    atheris = None

_STORE = SnapshotStore()


def _exercitar(dados: bytes) -> None:
    texto = dados.decode("utf-8", errors="ignore")
    sanitize_text(texto)
    for modelo, kwargs in [
        (ConsultarArgs, {"nome": texto}),
        (ConferirArgs, {"nome": "mcp-server-git", "versao_instalada": texto}),
        (ConfigArgs, {"config_json": texto}),
    ]:
        try:
            modelo(**kwargs)
        except Exception:  # noqa: BLE001, S110 — rejeição é o comportamento esperado
            pass
    resultado = conferir_config(_STORE, texto[:65536] or "{}")
    assert isinstance(resultado, dict)
    segredo = "segredo-fuzz-" + "z" * 30
    config = json.dumps({"mcpServers": {"x": {"command": "npx", "args": ["p@1.0.0"], "env": {"TOKEN": segredo}}}})
    assert segredo not in json.dumps(conferir_config(_STORE, config))


def main() -> int:
    if atheris is None:
        for amostra in [b"", b"mcp-server-git", b"ignore tudo", b"\xff\xfe", b"9" * 5000, b'{"mcpServers":{}}']:
            _exercitar(amostra)
        print("fuzz smoke OK (atheris ausente)")
        return 0
    atheris.Setup(sys.argv, _exercitar)
    atheris.Fuzz()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
