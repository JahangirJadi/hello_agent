"""Config approach #3: global defaults.

The client is registered once as the SDK-wide default with
set_default_openai_client(), tracing is disabled, and the OpenAI API mode is
pinned to chat_completions (Gemini's OpenAI-compatible endpoint does not speak
the Responses API). The Agent then just names the model as a string.
"""

import os

from dotenv import load_dotenv
from openai import AsyncOpenAI

from agents import (
    Agent,
    Runner,
    set_default_openai_api,
    set_default_openai_client,
    set_tracing_disabled,
)

load_dotenv()
set_tracing_disabled(True)
set_default_openai_api("chat_completions")  # Gemini endpoint = chat completions only

client = AsyncOpenAI(
    api_key=os.getenv("GEMINI_API_KEY"),
    base_url=os.getenv("GEMINI_BASE_URL", "https://generativelanguage.googleapis.com/v1beta/openai/"),
)
set_default_openai_client(client)  # <-- client registered GLOBALLY

agent = Agent(  # model is just a string, resolved via the default client
    name="Global-Level Config",
    instructions="You are a helpful assistant. Answer concisely.",
    model=os.getenv("GEMINI_MODEL", "gemini-3.7-flash"),
)


def main():
    result = Runner.run_sync(agent, input="How many moons does Earth have?")
    print(result.final_output)


if __name__ == "__main__":
    main()
