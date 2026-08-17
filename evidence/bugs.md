# Breakage Lab — 6 planted bugs in broken_agent.py

Found and fixed iteratively: run → hit the first remaining bug → fix it → run again.
The tracebacks below are the *real* terminal errors from each run, in the order they
were hit. `fixed_agent.py` is the fully repaired file.

| # | Exact error line | Root cause | Fix | How you figured it out |
|---|------------------|------------|-----|------------------------|
| 1 | `File "broken_agent.py", line 23, in <module>` — `model = OpenAIChatCompletionsModel(`<br>`TypeError: OpenAIChatCompletionsModel.__init__() got an unexpected keyword argument 'client'` | Wrong keyword name: `OpenAIChatCompletionsModel` takes `openai_client=`, not `client=`. | Rename `client=` → `openai_client=` | Ran the script; Python complained before any network call, naming the unexpected kwarg. Checked the constructor signature. |
| 2 | `File "broken_agent.py", line 29, in <module>` — `agent = Agent(`<br>`TypeError: Agent.__init__() got an unexpected keyword argument 'instuctions'` | Typo in the Agent field: `instuctions` instead of `instructions` (the actual SDK field). | Rename `instuctions=` → `instructions=` | Same TypeError pattern — the traceback showed `^` pointing at the `Agent(` call and named the bad kwarg. |
| 3 | `File "broken_agent.py", line 35, in <module>` — `print(os.environ["THIS_VAR_DOES_NOT_EXIST"])`<br>`KeyError: 'THIS_VAR_DOES_NOT_EXIST'` | `os.environ[...]` raises `KeyError` when the variable is absent. `.env` is loaded with `load_dotenv()`, but a var that doesn't exist anywhere still crashes. | Use `os.getenv("THIS_VAR_DOES_NOT_EXIST", "")` (safe default) instead of direct `os.environ[...]` indexing | Script crashed instantly with `KeyError`. The value was never needed — only printed — so a defaulting read was the obvious fix. |
| 4 | `File "broken_agent.py", line 38, in <module>` — `run_config = RunConfig(`<br>`TypeError: RunConfig.__init__() got an unexpected keyword argument 'modle'` | Typo: `RunConfig` has a `model` field, not `modle`. | Rename `modle=` → `model=` | Same "unexpected keyword argument" TypeError pattern as bugs 1–2; the fix target is visible in the error text. |
| 5 | `File "broken_agent.py", line 43, in <module>` — `result = Runner.runssync(...)`<br>`AttributeError: type object 'Runner' has no attribute 'runssync'. Did you mean: 'run_sync'?` | Typo in the runner method name: `runssync` isn't a method. | Rename `Runner.runssync(` → `Runner.run_sync(` | AttributeError fired at the call site before any LLM call; the `Did you mean: 'run_sync'?` hint confirmed the fix. |
| 6 | `File "broken_agent.py", line 46, in <module>` — `print(result.final_ouput)`<br>`AttributeError: 'RunResult' object has no attribute 'final_ouput'. Did you mean: 'final_output'?` | Typo on the result attribute: `final_ouput` vs the real `final_output`. This bug only appears *after* a successful model call. | Rename `final_ouput` → `final_output` | The run succeeded (agent answered) but the print failed. The `Did you mean: 'final_output'?` hint pointed straight at it. |

## How to reproduce the lab

```
uv run broken_agent.py     # fails on bug 1 (line 23)
# fix one bug, re-run; each re-run reveals the next bug (lines 29, 35, 38, 43, 46)
uv run fixed_agent.py      # repaired — prints "Hello"
```

Full tracebacks are in `output.log`.
