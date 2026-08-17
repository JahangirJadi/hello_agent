"""Config approach #2: model passed via RunConfig, not the Agent.

The Agent is provider-agnostic. The model (and hence the provider) is decided
at RUN time by the caller through RunConfig(model=...). Same agent code, any model.
"""

import os

from dotenv import load_dotenv
from openai import AsyncOpenAI

from agents import Agent, OpenAIChatCompletionsModel, RunConfig, Runner, set_tracing_disabled

load_dotenv()
set_tracing_disabled(True)

client = AsyncOpenAI(
    api_key=os.getenv("GEMINI_API_KEY"),
    base_url=os.getenv("GEMINI_BASE_URL", "https://generativelanguage.googleapis.com/v1beta/openai/"),
)

agent = Agent(  # note: NO model= here
    name="Run-Level Config",
    instructions="You are a helpful assistant. Answer concisely.",
)

run_config = RunConfig(
    model=OpenAIChatCompletionsModel(  # <-- model lives at the RUNNER level
        model=os.getenv("GEMINI_MODEL", "gemini-3.7-flash"),
        openai_client=client,
    ),
)


def main():
    result = Runner.run_sync(agent, input="Which planet is known as the Red Planet?", run_config=run_config)
    print(result.final_output)


if __name__ == "__main__":
    main()
