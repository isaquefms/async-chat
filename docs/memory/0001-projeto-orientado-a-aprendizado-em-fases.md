# 0001 — Projeto orientado a aprendizado de Django async em fases

**Status:** Aceita

## Contexto

O dono do projeto quer aprender, na prática, os recursos assíncronos modernos do Django
(ASGI, async views, async ORM, streaming/SSE, Channels). Aprender todos os conceitos de
uma vez, num projeto já completo, dilui o aprendizado e mistura muitas novidades.

## Decisão

O produto escolhido é um **chat ao vivo com LLM**, construído em **fases incrementais**.
Cada fase entrega um marco funcional e introduz **um** conceito async novo sobre uma base
que já funciona. O objetivo primário é o aprendizado, não o produto.

As fases estão detalhadas em [docs/plano.md](../plano.md).

## Consequências

- O design prioriza clareza didática; às vezes uma escolha "mais simples para aprender"
  vence uma "mais pronta para produção" (e isso é registrado quando relevante).
- Há um checklist de progresso em `docs/plano.md` para retomar de onde parou.
- Ao implementar, espera-se explicar o conceito async exercitado, não só entregar código.
