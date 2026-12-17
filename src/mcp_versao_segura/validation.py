"""Validação de entrada de cada tool (baseline M1).

Nenhum argumento chega à lógica sem Pydantic, com ``extra="forbid"``:
campo desconhecido é rejeitado. Nome de servidor e versão têm formato
fechado; a configuração do agente entra como texto JSON limitado, é
lida só localmente e nunca ecoada com segredo (ver snapshot.py).
Sem shell, sem caminho de arquivo, sem URL buscada: nenhuma tool aceita
comando para executar nem endereço para acessar.
"""

from __future__ import annotations

import re

from pydantic import BaseModel, ConfigDict, field_validator

NOME_MAX = 120
CONFIG_MAX = 65536
_NOME_RE = re.compile(r"^[@A-Za-z0-9][@A-Za-z0-9._/-]*$")
_VERSAO_RE = re.compile(r"^v?\d+(\.\d+){0,3}([-+][0-9A-Za-z.-]+)?$")
_SEVERIDADES = {"crítica", "alta", "média", "baixa", "mista", "todas"}


class _Base(BaseModel):
    model_config = ConfigDict(extra="forbid")


def _nome_valido(v: object) -> str:
    if not isinstance(v, str):
        raise ValueError("nome deve ser texto")
    nome = v.strip()
    if not nome or len(nome) > NOME_MAX:
        raise ValueError(f"nome deve ter de 1 a {NOME_MAX} caracteres")
    if not _NOME_RE.match(nome) or ".." in nome or nome.startswith("-"):
        raise ValueError("nome de servidor com caracteres não permitidos")
    return nome


def _versao_valida(v: object) -> str:
    if not isinstance(v, str):
        raise ValueError("versão deve ser texto (ex.: 2.7.0)")
    versao = v.strip()
    if len(versao) > 64 or not _VERSAO_RE.match(versao):
        raise ValueError("versão fora do formato esperado (ex.: 2.7.0)")
    return versao.lstrip("v")


class ConsultarArgs(_Base):
    nome: str

    @field_validator("nome", mode="before")
    @classmethod
    def _nome(cls, v: object) -> str:
        return _nome_valido(v)


class ConferirArgs(_Base):
    nome: str
    versao_instalada: str

    @field_validator("nome", mode="before")
    @classmethod
    def _nome(cls, v: object) -> str:
        return _nome_valido(v)

    @field_validator("versao_instalada", mode="before")
    @classmethod
    def _versao(cls, v: object) -> str:
        return _versao_valida(v)


class ConfigArgs(_Base):
    config_json: str

    @field_validator("config_json", mode="before")
    @classmethod
    def _config(cls, v: object) -> str:
        if not isinstance(v, str):
            raise ValueError("config_json deve ser o texto JSON da configuração")
        if not v.strip():
            raise ValueError("config_json vazio")
        if len(v) > CONFIG_MAX:
            raise ValueError(f"config_json acima do teto de {CONFIG_MAX} caracteres")
        return v


class AdvisoriesArgs(_Base):
    severidade: str = "todas"

    @field_validator("severidade", mode="before")
    @classmethod
    def _severidade(cls, v: object) -> str:
        if not isinstance(v, str) or v.strip().lower() not in _SEVERIDADES:
            raise ValueError("severidade deve ser crítica, alta, média, baixa, mista ou todas")
        return v.strip().lower()
