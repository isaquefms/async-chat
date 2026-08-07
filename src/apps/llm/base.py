"""Contrato (interface) de um provider de LLM.

A ideia central do app `llm` (ver docs/memory/0005): quem consome o LLM — views, e depois
consumers de WebSocket — depende só deste protocolo, nunca de uma implementação concreta.
Hoje a implementação é um mock (mock.py); amanhã pode ser um modelo local ou uma API.
Trocar a implementação não exige mudar nenhuma linha de quem consome.

`stream` é uma corrotina geradora: declarada com `async def` + `yield`, ela devolve um
`AsyncIterator[str]`. Quem consome itera com `async for token in provider.stream(prompt)`,
recebendo cada pedaço da resposta assim que ele fica pronto — em vez de esperar o texto inteiro.
"""
from collections.abc import AsyncIterator
from typing import Protocol, runtime_checkable


@runtime_checkable
class LLMProvider(Protocol):
    def stream(self, prompt: str) -> AsyncIterator[str]:
        """Emite a resposta ao `prompt` em pedaços (tokens), de forma assíncrona."""
        ...
