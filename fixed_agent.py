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

custom_client = AsyncOpenAI(
    api_key=os.getenv("GEMINI_API_KEY"),
    base_url=os.getenv("GEMINI_BASE_URL", "https://generativelanguage.googleapis.com/v1beta/openai/"),
)

# BUG 6: wrong keyword argument name
model = OpenAIChatCompletionsModel(
    model=os.getenv("GEMINI_MODEL", "gemini-3.7-flash"),
    openai_client=custom_client,
)

# BUG 1: misspelled keyword argument
agent = Agent(
    name="Broken Agent",
    instructions="You are a helpful assistant. Answer concisely.",
)

# BUG 4: KeyError from os.environ
print(os.getenv("THIS_VAR_DOES_NOT_EXIST", ""))

# BUG 2: misspelled RunConfig keyword argument
run_config = RunConfig(
    model=model,
)

# BUG 3: misspelled runner method name
result = Runner.run_sync(agent, input="Say hello in one word.", run_config=run_config)

# BUG 5: misspelled result attribute
print(result.final_output)
