"""ESP-11 e ESP-14 de 29/12/2026: corrida no limite e caso de uso da consulta.

Ator: pessoa que vai instalar servidor MCP. Objetivo: saber a versao
corrigida antes de instalar. Principal encontrado, alternativo fora da
base sem chute de seguranca e excecao de limite cobertos.
"""

import json
import threading

import pytest
from pydantic import ValidationError

from mcp_versao_segura.rate_limit import RateLimiter, RateLimitError
from mcp_versao_segura.tools import versao_segura_consultar, versao_segura_listar
from mcp_versao_segura.validation import ConsultarArgs


def test_corrida_paralela_consume_exatamente_o_teto() -> None:
    limite = RateLimiter(limite=10, janela=60.0)
    barreira = threading.Barrier(40)
    aceitos: list[int] = []
    recusados: list[int] = []

    def chamar() -> None:
        barreira.wait()
        try:
            limite.check("consultar")
            aceitos.append(1)
        except RateLimitError:
            recusados.append(1)

    fios = [threading.Thread(target=chamar) for _ in range(40)]
    for fio in fios:
        fio.start()
    for fio in fios:
        fio.join()
    assert len(aceitos) == 10 and len(recusados) == 30
    limite.check("outra_tool")


def _payload(texto: str) -> dict:
    inicio = texto.find("{")
    return json.loads(texto[inicio : texto.rfind("}") + 1])


def test_caso_de_uso_principal_e_alternativo_sem_chute() -> None:
    lista = _payload(versao_segura_listar())
    nome = lista["servidores"][0]["nome"]
    achado = _payload(versao_segura_consultar(ConsultarArgs(nome=nome)))
    assert achado["encontrado"] is True
    fora = _payload(
        versao_segura_consultar(ConsultarArgs(nome="servidor-que-nao-existe-29-12"))
    )
    assert fora["encontrado"] is False


def test_adivinhacao_de_erro_nome_vazio_e_longo() -> None:
    with pytest.raises(ValidationError):
        ConsultarArgs(nome="")
    with pytest.raises(ValidationError):
        ConsultarArgs(nome="x" * 5000)
