"""Provider switch: one Agent definition, two providers.

MODEL_PROVIDER in .env decides which client/model is built:

    MODEL_PROVIDER=gemini  -> AsyncOpenAI pointed at Google's OpenAI-compatible
                             endpoint (GEMINI_BASE_URL) with the Gemini key.
    MODEL_PROVIDER=openai  -> AsyncOpenAI pointed at api.openai.com.

The Agent(...) definition below is byte-for-byte identical for both providers:
it carries NO model and NO client. Provider + model are injected at RUN time
via RunConfig, so nothing in the agent needs to change when we switch.
"""

import os
import time

from dotenv import load_dotenv
from openai import AsyncOpenAI

from agents import (
    Agent,
    OpenAIChatCompletionsModel,
    RunConfig,
    Runner,
    set_tracing_disabled,
)

load_dotenv()
set_tracing_disabled(True)

QUESTION = "In one sentence, what is the greenhouse effect?"


def build_model(provider: str):
    """Build the (client, model) pair for the requested provider."""
    provider = provider.strip().lower()
    if provider == "openai":
        client = AsyncOpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        model_name = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    else:  # gemini
        client = AsyncOpenAI(
            api_key=os.getenv("GEMINI_API_KEY"),
            base_url=os.getenv("GEMINI_BASE_URL", "https://generativelanguage.googleapis.com/v1beta/openai/"),
        )
        model_name = os.getenv("GEMINI_MODEL", "gemini-3.7-flash")
    model = OpenAIChatCompletionsModel(model=model_name, openai_client=client)
    return client, model, model_name


# The one Agent definition. Identical for both providers — the provider lives
# entirely outside this object (in RunConfig).
agent = Agent(
    name="Provider Switch Agent",
    instructions="You are a helpful assistant. Answer concisely.",
)


def main():
    provider = os.getenv("MODEL_PROVIDER", "gemini")
    client, model, model_name = build_model(provider)
    run_config = RunConfig(model=model)

    print(f"provider : {provider}")
    print(f"model    : {model_name}")
    print(f"base_url : {client.base_url}")

    start = time.perf_counter()
    result = Runner.run_sync(agent, input=QUESTION, run_config=run_config)
    latency = time.perf_counter() - start

    print(f"latency  : {latency:.2f}s")
    print(f"answer   : {result.final_output}")


if __name__ == "__main__":
    main()
