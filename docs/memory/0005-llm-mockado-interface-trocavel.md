# 0005 — LLM mockado atrás de uma interface trocável

**Status:** Aceita

## Contexto

O foco do projeto é o backend async do Django, não a integração com um modelo específico.
Depender de uma API/modelo real desde o começo adiciona custo, configuração e I/O instável
que atrapalham o aprendizado dos conceitos async.

## Decisão

Definir um **protocolo de provider** em `apps/llm/base.py`
(`async def stream(prompt) -> AsyncIterator[str]`) e começar com uma implementação **mock**
(`apps/llm/mock.py`) que "digita" uma resposta token a token usando `asyncio.sleep`.
Views/consumers dependem só do protocolo. Mais tarde, troca-se por um modelo local
(ex: Ollama) ou API implementando o mesmo contrato — sem mudar quem consome.

## Consequências

- Streaming async exercitado desde a Fase 1 sem custo nem dependência externa.
- Testes ficam determinísticos e rápidos (I/O externo isolado atrás da interface).
- A escolha do modelo real fica adiada para a Fase 5, como decisão separada.
