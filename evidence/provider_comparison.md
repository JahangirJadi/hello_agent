# Provider Comparison — Gemini vs OpenAI

Same question, same `Agent(...)` definition (byte-for-byte identical), switched
only by `MODEL_PROVIDER` in `.env`. Everything is injected at run time through
`RunConfig`; the agent itself has no model and no client.

## How it was run

```
MODEL_PROVIDER=gemini uv run main.py
MODEL_PROVIDER=openai uv run main.py
```

Question asked: **"In one sentence, what is the greenhouse effect?"**

## Gemini (gemini-3.7-flash)

```
provider : gemini
model    : gemini-3.7-flash
base_url : https://generativelanguage.googleapis.com/v1beta/openai/
latency  : 9.67s   (observed on the logged run; varies 2–10s per call)
answer   : The greenhouse effect is a natural process where gases in Earth's
           atmosphere trap heat from the Sun, keeping the planet warm enough
           to sustain life.
```

Note: the response text is non-deterministic between runs (LLM sampling), and
latency swings a lot. What is stable: the mechanism — same agent, same prompt,
one `.env` line flips the provider.

## OpenAI (gpt-4o-mini) — no key configured

The provider switch works exactly as designed: `main.py` picked up
`MODEL_PROVIDER=openai`, built the OpenAI client and pointed at
`https://api.openai.com/v1/`. The run failed only at authentication because
`OPENAI_API_KEY` is blank in `.env`:

```
openai.AuthenticationError: Error code: 401 - {'error': {'message':
'Incorrect API key provided: # leave *********************** one. You can find
your API key at https://platform.openai.com/account/api-keys.',
'type': 'invalid_request_error', 'param': None, 'code': 'invalid_api_key'}}
```

So no OpenAI response could be captured. The design itself is proven: flipping
one line in `.env` is enough to change the provider — auth is the only blocker.

## Two differences noticed

1. **Endpoint shape.** OpenAI is the native host (`api.openai.com/v1`), while
   Gemini has to be reached through a shim: `generativelanguage.googleapis.com/v1beta/openai/`.
   Gemini's API is *not* OpenAI-native — the OpenAI-compatible layer is bolted
   on, so any OpenAI SDK feature Gemini hasn't implemented will silently change
   behaviour (see #2).

2. **Thinking tokens vs. the OpenAI budget.** Gemini 3.7 Flash spends part of
   the `max_tokens` budget on internal reasoning before it emits the visible
   answer. With a tight `max_tokens` (e.g. 50), Gemini returned
   `finish_reason="length"` with `content=None` — nothing to print. The same
   call on a conventional OpenAI model like gpt-4o-mini would return text
   directly. This matters for production: budget must account for hidden
   reasoning tokens when provider = gemini.
