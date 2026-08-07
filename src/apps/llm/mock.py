"""Provider de LLM falso, para exercitar streaming async sem custo nem dependência externa.

Ele monta uma resposta determinística a partir do prompt e a "digita" token a token, com um
pequeno atraso entre cada um — simulando um modelo gerando texto. O atraso é o que torna o
streaming visível: sem ele, tudo chegaria praticamente de uma vez.
"""
import asyncio
from collections.abc import AsyncIterator


class MockLLM:
    """Implementa o protocolo LLMProvider (ver base.py) gerando texto fake."""

    def __init__(self, delay: float = 0.06) -> None:
        # Atraso entre tokens, em segundos. É um `await asyncio.sleep`, não um sleep
        # bloqueante: durante a espera o event loop fica livre para atender outras conexões.
        self.delay = delay

    async def stream(self, prompt: str) -> AsyncIterator[str]:
        reply = self._reply_for(prompt)
        for token in self._tokenize(reply):
            await asyncio.sleep(self.delay)
            yield token

    def _reply_for(self, prompt: str) -> str:
        prompt = (prompt or "").strip()
        if not prompt:
            return "Envie uma mensagem e eu respondo — token a token, via streaming."
        return (
            f"Você disse: “{prompt}”. "
            "Esta é uma resposta simulada, transmitida pedaço a pedaço para você ver o "
            "streaming assíncrono em ação. Cada palavra chega com um pequeno atraso, como "
            "se um modelo de verdade estivesse digitando a resposta em tempo real."
        )

    def _tokenize(self, text: str) -> list[str]:
        # Quebra em "tokens" simples (palavras), preservando o espaço para reconstruir o texto.
        words = text.split(" ")
        return [w + " " for w in words[:-1]] + [words[-1]]
