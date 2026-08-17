"""Config approach #1: model passed directly into Agent(model=...).

The model object is glued to the agent at definition time. Switching models
means editing the Agent(...) constructor.
"""

import os

from dotenv import load_dotenv
from openai import AsyncOpenAI

from agents import Agent, OpenAIChatCompletionsModel, Runner, set_tracing_disabled

load_dotenv()
set_tracing_disabled(True)

client = AsyncOpenAI(
    api_key=os.getenv("GEMINI_API_KEY"),
    base_url=os.getenv("GEMINI_BASE_URL", "https://generativelanguage.googleapis.com/v1beta/openai/"),
)

agent = Agent(
    name="Agent-Level Config",
    instructions="You are a helpful assistant. Answer concisely.",
    model=OpenAIChatCompletionsModel(  # <-- model lives INSIDE the Agent definition
        model=os.getenv("GEMINI_MODEL", "gemini-3.7-flash"),
        openai_client=client,
    ),
)


def main():
    result = Runner.run_sync(agent, input="Name the largest planet.")
    print(result.final_output)


if __name__ == "__main__":
    main()
