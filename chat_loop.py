"""Multi-turn chat loop that remembers previous turns.

Each turn passes result.to_input_list() (the conversation so far) plus the new
user message back into Runner.run_sync. Type `exit` to quit.
"""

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
    name="Chat Loop Agent",
    instructions="You are a helpful assistant. Answer concisely.",
)


def chat():
    messages = None
    print("Chat with the agent. Type 'exit' to quit.\n")
    while True:
        user_input = input("You: ").strip()
        if user_input.lower() == "exit":
            print("Bye!")
            break

        current_input = messages + [{"role": "user", "content": user_input}] if messages else user_input
        result = Runner.run_sync(agent, input=current_input, run_config=run_config)

        print(f"Agent: {result.final_output}\n")
        messages = result.to_input_list()


if __name__ == "__main__":
    chat()
