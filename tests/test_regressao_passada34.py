"""Regressão nomeada — auditoria quíntupla 17/12/2026, passadas 3/4.

1.1 pré-release nunca é release segura; 1.2 redação não ecoa JWT,
segredo curto/só letras nem caminho local; 1.3 base dentro do pacote
instalado (package-data); fonte primária com URL ou rótulo rebaixado.
"""

from __future__ import annotations

import copy
import json
from pathlib import Path

import pytest

from mcp_versao_segura.snapshot import (
    SnapshotStore,
    comparar_versoes,
    conferir_config,
    eh_pre_release,
    parse_versao,
    validar_snapshot,
    veredito,
)

RAIZ = Path(__file__).resolve().parent.parent


def _registro():
    return SnapshotStore().buscar("mcp-server-git")


@pytest.mark.parametrize("versao", ["2.8.0-beta.1", "2.8.0-rc.1", "2.9.0-beta", "2.7.0-alpha"])
def test_regressao_1_1_pre_release_nunca_segura(versao):
    resultado = veredito(_registro(), versao)
    assert resultado["selo_versao_segura"] is False
    assert resultado["veredito"] != "segura"
    assert eh_pre_release(versao) is True


def test_regressao_1_1_pre_release_abaixo_da_corrigida_e_vulneravel():
    assert veredito(_registro(), "2.7.0-rc.1")["veredito"] == "vulneravel"
    assert comparar_versoes("2.8.0-beta.2", "2.8.0-beta.10") == -1
    assert comparar_versoes("2.8.0+build.5", "2.8.0") == 0
    assert parse_versao("9" * 5000) is None  # teto anti-DoS (1.4)


def test_regressao_1_2_redacao_jwt_curto_e_caminho():
    # JWT de exemplo montado em pedaços para não tripar o gitleaks.
    jwt = ".".join(["eyJhbGciOiJIUzI1NiJ9", "eyJzdWIiOiIxMjM0NTY3ODkwIn0", "assinaturaExemplo123"])
    base64 = "aGVsbG8rd29ybGQv" + "ZXhlbXBsby=="
    config = {
        "mcpServers": {
            "x": {
                "command": "C:\\Users\\maria-silva\\bin\\servidor.exe",
                "args": [
                    "mcp-server-git@2.8.0",
                    "--token",
                    "curto123",
                    "--api-key",
                    "soletrasminusculas",
                    jwt,
                    base64,
                    "/home/maria-silva/projeto/servidor.py",
                    "C:\\Users\\maria-silva\\segredo.txt",
                    "--config=/home/maria-silva/config.json",
                ],
            }
        }
    }
    texto = json.dumps(conferir_config(SnapshotStore(), json.dumps(config)), ensure_ascii=False)
    for vazado in (jwt, base64, "curto123", "soletrasminusculas", "maria-silva", "/home/"):
        assert vazado not in texto
    linha = json.loads(texto)["servidores"][0]
    assert linha["comando"] == "servidor.exe"
    assert linha["argumentos_redigidos"].count("[redigido]") >= 5


def test_regressao_1_3_base_dentro_do_pacote():
    pacote = RAIZ / "src" / "mcp_versao_segura" / "data" / "snapshot.json"
    assert pacote.exists()
    assert pacote.read_bytes() == (RAIZ / "data" / "snapshot.json").read_bytes()
    pyproject = (RAIZ / "pyproject.toml").read_text(encoding="utf-8")
    assert "[tool.setuptools.package-data]" in pyproject
    assert 'mcp_versao_segura = ["data/*.json"]' in pyproject
    # Store carrega da cópia do pacote (layout instalado), não só do repo.
    store = SnapshotStore(pacote)
    assert store.buscar("mcp-server-git")["versao_recomendada"] == "2.8.0"


def test_regressao_fonte_primaria_exige_url():
    dados = copy.deepcopy(SnapshotStore().dados)
    assert dados["fonte_tipo"] == "primaria"
    assert dados["fonte_url"].startswith("https://github.com/modelcontextprotocol/servers/releases/")
    assert all(r["url"].startswith("https://") for r in dados["releases"])
    sem_url = copy.deepcopy(dados)
    sem_url["fonte_url"] = None
    assert any("primaria" in p for p in validar_snapshot(sem_url))
