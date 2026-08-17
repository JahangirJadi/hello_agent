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

model = OpenAIChatCompletionsModel(
    model=os.getenv("GEMINI_MODEL", "gemini-3.7-flash"),
    openai_client=client,
)

agent = Agent(
    name="Hello Agent",
    instructions="You are a helpful assistant. Answer concisely.",
    model=model,
)


def main():
    result = Runner.run_sync(agent, input="Tell me a one-line fact about planets.")
    print(result.final_output)


if __name__ == "__main__":
    main()
