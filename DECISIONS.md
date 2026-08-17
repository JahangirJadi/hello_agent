# DECISIONS — Three Ways to Configure the Model

The same job — "run this agent on Gemini" — done at three different levels.
Which one you pick depends on **who owns the decision** and **how often it
changes**.

## 1. Agent level — `config_agent_level.py`

The model object is baked into the `Agent` constructor:

```python
agent = Agent(
    name="Agent-Level Config",
    instructions="...",
    model=OpenAIChatCompletionsModel(model="gemini-3.7-flash", openai_client=client),
)
```

**When it fits:** the model is a *property of the agent itself* — fixed, part of
the agent's identity, never swapped at runtime. Code is self-contained: one
place, zero indirection.

**Use case:** a permanently deployed, single-model assistant (e.g. an internal
support bot that must always run on one specific model because prompt-tuning was
done against it). The model is part of the contract, not a knob.

## 2. Run level — `config_run_level.py`

The agent has **no model**. The caller supplies it at run time:

```python
agent = Agent(name="Run-Level Config", instructions="...")   # no model=

run_config = RunConfig(model=OpenAIChatCompletionsModel(...))
result = Runner.run_sync(agent, input=..., run_config=run_config)
```

**When it fits:** the *caller*, not the agent, should own the model decision.
Different invocations of the same agent may want different models. This is the
only approach that keeps one `Agent(...)` definition identical across providers
— which is exactly why `main.py` uses it (see Part D).

**Use case:** a shared code-review agent invoked by two teams — Team A on
Gemini for cost, Team B on OpenAI for maximum quality. The agent code never
changes; each caller passes their own `RunConfig`.

## 3. Global level — `config_global_level.py`

The client is registered once as the SDK-wide default, then every agent just
names a model string:

```python
set_default_openai_client(client)
set_default_openai_api("chat_completions")   # Gemini endpoint needs this
set_tracing_disabled(True)

agent = Agent(name="Global-Level Config", instructions="...", model="gemini-3.7-flash")
```

**When it fits:** a process where **everything** talks to the same backend —
fine in a small CLI or a script, risky in a big app that mixes providers (a
global default is process-wide and easy to forget you set).

**Use case:** a one-shot batch job / cron that runs dozens of agents, all on the
same Gemini account. Configure once at startup, then every agent body stays
short and readable.

## Why the switch only works via RunConfig (Part D)

The Part D constraint was: *the `Agent(...)` definition must be byte-for-byte
identical for both providers.* Agent-level (approach 1) violates it by
construction. Global-level (approach 3) *can* keep the source identical, but it
forces the whole process onto one provider and hides the switch. **Run-level
(approach 2) is the only one where the same agent object is genuinely
provider-agnostic** — the provider lives outside the agent, in `RunConfig`.
That is the design the `.env` switch in `main.py` relies on.

## Bonus gotchas observed

- `OpenAIChatCompletionsModel` requires `openai_client=` (a typo like
  `client=` throws `TypeError` — planted as a bug in Part F).
- With `set_default_openai_client`, the SDK still defaults to the **Responses**
  API. Gemini's endpoint only speaks **chat completions**, so
  `set_default_openai_api("chat_completions")` is mandatory at the global level
  — otherwise the run 400s.
