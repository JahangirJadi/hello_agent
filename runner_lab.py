"""Runner lab: demonstrate all three Runner.run* methods.

  1. Runner.run()          - async, awaited
  2. Runner.run_sync()     - synchronous wrapper
  3. Runner.run_streamed() - token-by-token over stream_events()

Each prints final_output, last_agent.name and len(new_items) from the result.
"""

import asyncio
import os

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

client = AsyncOpenAI(
    api_key=os.getenv("GEMINI_API_KEY"),
    base_url=os.getenv("GEMINI_BASE_URL", "https://generativelanguage.googleapis.com/v1beta/openai/"),
)
run_config = RunConfig(
    model=OpenAIChatCompletionsModel(
        model=os.getenv("GEMINI_MODEL", "gemini-3.7-flash"),
        openai_client=client,
    ),
)

agent = Agent(
    name="Runner Lab Agent",
    instructions="You are a helpful assistant. Answer concisely.",
)


def show_result(label: str, result) -> None:
    print(f"\n[{label}]")
    print(f"  final_output  : {result.final_output}")
    print(f"  last_agent    : {result.last_agent.name}")
    print(f"  len(new_items): {len(result.new_items)}")


async def run_async():
    result = await Runner.run(agent, input="What is the speed of light? Say it in one line.", run_config=run_config)
    show_result("Runner.run()   (async + await)", result)


def run_sync():
    result = Runner.run_sync(agent, input="What is the speed of light? Say it in one line.", run_config=run_config)
    show_result("Runner.run_sync()", result)


async def run_streamed():
    result = Runner.run_streamed(
        agent, input="What is the speed of light? Say it in one line.", run_config=run_config
    )
    print("\n[Runner.run_streamed()] tokens: ", end="")
    async for event in result.stream_events():
        if event.type == "raw_response_event" and hasattr(event.data, "delta"):
            print(event.data.delta, end="", flush=True)
    show_result("Runner.run_streamed() (after draining events)", result)


async def main():
    await run_async()
    await run_streamed()


if __name__ == "__main__":
    asyncio.run(main())
    run_sync()  # must run OUTSIDE the async event loop
