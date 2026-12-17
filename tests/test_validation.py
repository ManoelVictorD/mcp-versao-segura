"""Validação M1: formato fechado, extra=forbid, tetos."""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from mcp_versao_segura.validation import AdvisoriesArgs, ConferirArgs, ConfigArgs, ConsultarArgs


@pytest.mark.parametrize(
    "nome",
    ["", " ", "a" * 121, "nome com espaço", "../etc/passwd", "-rf", "nome;rm", "nome$(id)", 42, None, True],
)
def test_nome_invalido(nome):
    with pytest.raises(ValidationError):
        ConsultarArgs(nome=nome)


@pytest.mark.parametrize("versao", ["", "banana", "2.x", "2.7.0; rm -rf", "latest", 27, None])
def test_versao_invalida(versao):
    with pytest.raises(ValidationError):
        ConferirArgs(nome="mcp-server-git", versao_instalada=versao)


def test_extra_forbid():
    with pytest.raises(ValidationError):
        ConsultarArgs(nome="mcp-server-git", token="abc")  # noqa: S106 — campo proibido é o teste
    with pytest.raises(ValidationError):
        ConfigArgs(config_json="{}", comando="rm -rf /")


def test_config_teto_e_vazia():
    with pytest.raises(ValidationError):
        ConfigArgs(config_json="")
    with pytest.raises(ValidationError):
        ConfigArgs(config_json="x" * 65537)
    assert ConfigArgs(config_json="{}").config_json == "{}"


def test_severidade_fechada():
    assert AdvisoriesArgs().severidade == "todas"
    assert AdvisoriesArgs(severidade="CRÍTICA").severidade == "crítica"
    with pytest.raises(ValidationError):
        AdvisoriesArgs(severidade="gravíssima")
