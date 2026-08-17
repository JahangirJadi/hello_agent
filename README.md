# Hello Agent — OpenAI Agents SDK with a Provider Switch (OpenAI ⇄ Gemini)

One `Agent` definition that runs on **two different providers** — OpenAI and
Gemini — switched by changing a **single line in `.env`**. Built on the
[OpenAI Agents SDK](https://openai.github.io/openai-agents-python/) (which uses
the `openai` v2+/v3 SDK under the hood).

This project is also a lab: it demonstrates the three `Runner.run*` methods,
a multi-turn chat loop, a breakage lab with 6 planted bugs, and a handoff
between two provider-backed agents.

## Why Gemini — which model and why

`GEMINI_MODEL=gemini-3.7-flash`

Picked from Google's official model list (`ai.google.dev/gemini-api/docs/models`
and the live `generativelanguage.googleapis.com/v1beta/models` listing):

- **`gemini-3.7-flash` is the newest *stable* (GA) Flash model** at the time of
  writing (Aug 2026). The 3.x preview models (`gemini-3-flash-preview`, etc.)
  are labelled `preview` and can change or disappear; pinning a GA model keeps
  the repo reproducible.
- Verified to work through Google's **OpenAI-compatible endpoint**
  (`https://generativelanguage.googleapis.com/v1beta/openai/`), so the same
  `AsyncOpenAI` client works for both providers.
- Flash-class = fast + cheap, which fits a CLI demo and a free-tier budget.
- Caveat discovered during the build: `gemini-3.7-flash` spends part of the
  token budget on internal reasoning, so a tight `max_tokens` returns
  `finish_reason="length"` with empty output. Budget for thinking tokens.

## Setup

Requirements: **Python 3.11+** and [uv](https://docs.astral.sh/uv/).

```bash
uv init && uv add openai-agents python-dotenv   # already done in this repo
uv sync
cp .env.example .env                            # then fill in your keys
```

`.env`:

```env
GEMINI_API_KEY=your-gemini-key
OPENAI_API_KEY=            # leave blank if you don't have one
MODEL_PROVIDER=gemini      # gemini | openai   <-- THE switch
GEMINI_MODEL=gemini-3.7-flash
OPENAI_MODEL=gpt-4o-mini
GEMINI_BASE_URL=https://generativelanguage.googleapis.com/v1beta/openai/
```

`MODEL_PROVIDER` is the one line you change to flip providers. Keys are never
committed: `.env` is gitignored; only the keyless `.env.example` is pushed.

## How to run (every script runs standalone)

```bash
uv run hello_agent.py        # Part B: first agent on Gemini, prints final_output only
uv run config_agent_level.py # Part C: model inside Agent(model=...)
uv run config_run_level.py   # Part C: model via RunConfig at run time
uv run config_global_level.py# Part C: set_default_openai_client + set_tracing_disabled
MODEL_PROVIDER=gemini uv run main.py   # Part D: provider switch (same Agent)
MODEL_PROVIDER=openai uv run main.py   # Part D: needs a real OPENAI_API_KEY
uv run runner_lab.py         # Part E: run() / run_sync() / run_streamed()
uv run chat_loop.py          # Part E: multi-turn chat; type `exit` to quit
uv run broken_agent.py       # Part F: 6 planted bugs — fails on purpose
uv run fixed_agent.py        # Part F: the repaired agent
uv run handoff_demo.py       # Part G (bonus): triage → two Gemini-model agents
```

## Repo layout

```
README.md                  # this file
DECISIONS.md               # Part C: which config approach, when, and why
hello_agent.py             # Part B
config_agent_level.py      # Part C
config_run_level.py        # Part C
config_global_level.py     # Part C
main.py                    # Part D: provider switch
runner_lab.py              # Part E
chat_loop.py               # Part E
broken_agent.py            # Part F (deliberately broken)
fixed_agent.py             # Part F (repaired)
handoff_demo.py            # Part G (bonus)
evidence/
  provider_comparison.md   # Part D: Gemini vs OpenAI results + differences
  bugs.md                  # Part F: 6 bugs, real tracebacks, fixes
  output.log               # raw terminal output of every run
.env.example               # template without keys
```

## Design note

The `Agent(...)` definition in `main.py` is **byte-for-byte identical for both
providers** — it carries no model and no client. The provider is injected at
*run time* via `RunConfig(model=...)`. That's what makes "change one line in
.env" possible. See `DECISIONS.md` for the trade-offs of the three ways to
configure a model.

## Notes

- `set_tracing_disabled(True)` is called in each script: the default OpenAI
  tracing exporter tries to use whatever key it finds and spams
  `[non-fatal] Tracing client error 401` when that key isn't an OpenAI key.
- Budget: the whole demo makes well under ~50 model calls.
