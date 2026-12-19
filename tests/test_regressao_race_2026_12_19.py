"""Regressao 19/12/2026: alerta CodeQL 1 js/file-system-race.

A travessia do adversarial-ia-check conferia o tipo pelo Dirent e abria
por caminho seguindo symlink. A leitura precisa ser pelo descritor
aberto com O_NOFOLLOW e conferido com fstatSync.
"""

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def test_regressao_race_sistema_arquivos_adversarial_ia():
    codigo = (ROOT / "scripts" / "adversarial-ia-check.mjs").read_text(encoding="utf-8")
    assert "withFileTypes:true" in codigo
    assert "constants.O_RDONLY|constants.O_NOFOLLOW" in codigo
    assert "fstatSync(fd).isFile()" in codigo
    assert "readFileSync(fd,'utf8')" in codigo
    assert "openSync(p,'r')" not in codigo
