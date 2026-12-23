"""Regressao CLS 2026-12-23 (AUD-04): validade da base so no JavaScript.

Erro real: o numero "validade da base" nascia com travessao e a data
16/01/2027, vinda do fetch do snapshot, alargava a grade de numeros
pelo conteudo minimo; em 320 px a descricao do hero mudou de largura
(280 para 295,7 px) e subiu 31,3 px: CLS local 0,103, acima do
orcamento de 0,1. Correcao: estado inicial pre-renderizado no HTML
(validade e veredito inicial do exemplo padrao), identico ao que o
app.js escreve; itens da grade podem encolher (min-width: 0) para o
conteudo minimo nunca expandir a coluna do hero.
"""

from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
HTML = (RAIZ / "docs" / "index.html").read_text(encoding="utf-8")
CSS = (RAIZ / "docs" / "styles.css").read_text(encoding="utf-8")


def test_validade_pre_renderizada():
    assert '<dd id="num-validade">16/01/2027</dd>' in HTML


def test_veredito_inicial_pre_renderizado():
    assert 'class="veredito vulneravel"' in HTML
    assert "Vulnerável" in HTML and "instalada 2.6.0" in HTML


def test_grade_numeros_nao_expande_hero():
    assert ".hero > *, .numeros > div { min-width: 0; }" in CSS
