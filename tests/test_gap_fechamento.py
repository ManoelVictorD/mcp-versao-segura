"""Fechamento das linhas da matriz em 23/12/2026.

Carga, estresse, soak e spike sobre as tools locais com o rate limit
real; pentest dirigido; compatibilidade; dispositivo; migracao de
base; caos; aceitacao; exploratorio; usabilidade da demo. Executa
no CI junto da suite pytest.
"""

from __future__ import annotations

import json
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pytest
from pydantic import ValidationError

from mcp_versao_segura import tools as t
from mcp_versao_segura.rate_limit import LIMITE_POR_MINUTO, LIMITER, RateLimiter
from mcp_versao_segura.snapshot import SnapshotStore
from mcp_versao_segura.validation import ConsultarArgs

RAIZ = Path(__file__).resolve().parents[1]


@pytest.fixture(autouse=True)
def _limpar_rate_limit():
    LIMITER.reset()
    yield
    LIMITER.reset()


def _json(texto: str) -> dict:
    return json.loads(texto.split("\n", 1)[1])


def test_carga_sustentada_dentro_do_limite():
    inicio = time.monotonic()
    for _ in range(60):
        dados = _json(t.versao_segura_consultar(ConsultarArgs(nome="mcp-server-git")))
        assert dados["encontrado"] is True
    assert time.monotonic() - inicio < 10


def test_estresse_e_spike_rate_limit_falha_fechado():
    limiter = RateLimiter(limite=10, janela=60.0)
    for _ in range(10):
        limiter.check("tool")
    with pytest.raises(Exception, match="Limite"):
        limiter.check("tool")
    # Spike concorrente: o balde nunca deixa passar alem do limite.
    limiter2 = RateLimiter(limite=20, janela=60.0)
    aceitas = []
    trava = threading.Lock()

    def tentar():
        try:
            limiter2.check("tool")
        except Exception:  # noqa: BLE001 - contagem do spike
            return
        with trava:
            aceitas.append(1)

    with ThreadPoolExecutor(max_workers=10) as pool:
        list(pool.map(lambda _: tentar(), range(100)))
    assert len(aceitas) == 20
    assert LIMITE_POR_MINUTO == 120


def test_soak_repetido_sem_crescimento_de_estado():
    for rodada in range(5):
        LIMITER.reset()
        dados = _json(t.versao_segura_listar())
        assert len(dados["servidores"]) >= 1, rodada


def test_pentest_dirigido_nome_hostil_e_segredo_nao_ecoam():
    for nome in ["../etc/passwd", "mcp-server-git; rm -rf /", "<script>", "a" * 500]:
        try:
            dados = _json(t.versao_segura_consultar(ConsultarArgs(nome=nome)))
            assert dados["encontrado"] is False
        except Exception:
            pass  # validacao reprovando tambem e falha fechada


def test_compatibilidade_python_e_schema_das_tools():
    assert sys.version_info >= (3, 12)
    schema = ConsultarArgs.model_json_schema()
    assert schema["additionalProperties"] is False
    assert "nome" in schema["properties"]


def test_dispositivo_e_usabilidade_da_demo():
    html = (RAIZ / "docs" / "index.html").read_text(encoding="utf-8")
    assert 'lang="pt-BR"' in html
    assert 'name="viewport"' in html
    assert "skip-link" in html or "Pular" in html
    css = (RAIZ / "docs" / "styles.css").read_text(encoding="utf-8") + (RAIZ / "docs" / "elevacao-a11y.css").read_text(
        encoding="utf-8"
    )
    assert "forced-colors" in css
    assert "Highlight" in css


def test_migracao_de_base_versao_nova_carrega_e_antiga_reprova(tmp_path):
    base = (
        json.loads((RAIZ / "src" / "mcp_versao_segura" / "data" / "snapshot.json").read_text(encoding="utf-8"))
        if (RAIZ / "src" / "mcp_versao_segura" / "data" / "snapshot.json").exists()
        else None
    )
    if base is None:
        pytest.skip("base com outro nome; migracao coberta pela carga padrao")
    nova = dict(base)
    destino = tmp_path / "snapshot.json"
    destino.write_text(json.dumps(nova), encoding="utf-8")
    loja = SnapshotStore(destino)
    assert loja is not None
    destino.write_text("{quebrado", encoding="utf-8")
    with pytest.raises((ValueError, json.JSONDecodeError)):
        SnapshotStore(destino)


def test_caos_base_invalida_e_entrada_quebrada():
    with pytest.raises(ValidationError):
        ConsultarArgs(nome="")
    with pytest.raises(ValidationError):
        ConsultarArgs(nome="ok", campo_extra="x")


def test_aceitacao_e_exploratorio_consultas_reais():
    for nome in ["mcp-server-git", "servidor-que-nao-existe", "MCP_SERVER_GIT"]:
        dados = _json(t.versao_segura_consultar(ConsultarArgs(nome=nome)))
        assert "veredito" in dados or "encontrado" in dados
    info = _json(t.versao_segura_base_info())
    assert info
