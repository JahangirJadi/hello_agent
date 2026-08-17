"""Bonus: route between two providers' agents with a handoff.

Only a Gemini key is available, so the two agents run on two different Gemini
models (gemini-3.7-flash and gemini-2.5-flash). A triage agent reads the user's
request and hands off to whichever agent fits. Swap the model strings in .env
and this becomes Gemini-vs-OpenAI with zero other changes.
"""

import os

from dotenv import load_dotenv
from openai import AsyncOpenAI

from agents import Agent, OpenAIChatCompletionsModel, RunConfig, Runner, handoff, set_tracing_disabled

load_dotenv()
set_tracing_disabled(True)

base = os.getenv("GEMINI_BASE_URL", "https://generativelanguage.googleapis.com/v1beta/openai/")


def model_for(name: str) -> OpenAIChatCompletionsModel:
    return OpenAIChatCompletionsModel(
        model=name,
        openai_client=AsyncOpenAI(api_key=os.getenv("GEMINI_API_KEY"), base_url=base),
    )


scientist = Agent(
    name="Scientist Agent",
    instructions="You are a precise scientist. Answer factually and cite units.",
    model=model_for(os.getenv("GEMINI_MODEL", "gemini-3.7-flash")),
)

poet = Agent(
    name="Poet Agent",
    instructions="You are a poet. Reply in rhyming verse.",
    model=model_for(os.getenv("GEMINI_MODEL", "gemini-2.5-flash")),
)

triage = Agent(
    name="Triage Agent",
    instructions=(
        "Route the user to the right agent: scientific/factual questions go to "
        "Scientist Agent, creative/poetic requests go to Poet Agent."
    ),
    handoffs=[handoff(scientist), handoff(poet)],
)


def main():
    for question in [
        "How fast does Earth travel around the Sun?",
        "Write me a short poem about the ocean.",
    ]:
        run_config = RunConfig(model=model_for(os.getenv("GEMINI_MODEL", "gemini-3.7-flash")))
        result = Runner.run_sync(triage, input=question, run_config=run_config)
        print(f"Q: {question}")
        print(f"handled by : {result.last_agent.name}")
        print(f"answer     : {result.final_output}\n")


if __name__ == "__main__":
    main()
