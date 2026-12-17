"""Rate limiting por tool (baseline M2).

Cada tool tem um balde próprio: 120 chamadas por minuto. Estourou, a
tool devolve erro de limite em vez de executar — o servidor nunca vira
amplificador de rajada de um agente descontrolado. Em memória, por
processo, sem persistência e sem dado de usuário (M6).
"""

from __future__ import annotations

import threading
import time

LIMITE_POR_MINUTO = 120
JANELA_SEGUNDOS = 60.0


class RateLimitError(Exception):
    """Levantado quando a tool estourou o limite de chamadas por minuto."""

    def __init__(self, tool: str, limite: int = LIMITE_POR_MINUTO) -> None:
        super().__init__(f"Limite de {limite} chamadas/minuto atingido para a tool '{tool}'. Aguarde e tente de novo.")
        self.tool = tool
        self.limite = limite


class RateLimiter:
    """Balde de tokens simples por tool, com relógio monotônico."""

    def __init__(self, limite: int = LIMITE_POR_MINUTO, janela: float = JANELA_SEGUNDOS) -> None:
        self.limite = limite
        self.janela = janela
        self._tokens: dict[str, list[float]] = {}
        self._lock = threading.Lock()

    def check(self, tool: str) -> None:
        """Consome um token da tool ou levanta RateLimitError."""
        agora = time.monotonic()
        with self._lock:
            chamadas = [t for t in self._tokens.get(tool, []) if agora - t < self.janela]
            if len(chamadas) >= self.limite:
                raise RateLimitError(tool, self.limite)
            chamadas.append(agora)
            self._tokens[tool] = chamadas

    def reset(self) -> None:
        """Limpa todos os contadores (uso em testes)."""
        with self._lock:
            self._tokens.clear()


LIMITER = RateLimiter()
