import os
import asyncio
from google.adk.agents import Agent
from google.adk.models.google_llm import Gemini
from google.adk.runners import InMemoryRunner
from google.adk.tools import google_search
from google.genai import types
try:
    # Hardcoded API key - replace with your actual API key
    GOOGLE_API_KEY = "GOOGLE_API_KEY_HERE"
    # Alternatively, you can also use environment variable as fallback
    if not GOOGLE_API_KEY:
        GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")  
    if not GOOGLE_API_KEY or GOOGLE_API_KEY.startswith("YOUR_CODE_HERE"):
        raise ValueError("GOOGLE_API_KEY not found. Please set it in the code or environment variables")
    
    os.environ["GOOGLE_API_KEY"] = GOOGLE_API_KEY
    print("✅ Gemini API key setup complete.")
except Exception as e:
    print(
        f"🔑 Authentication Error: {e}"
    )

print("✅ ADK components imported successfully.")
retry_config=types.HttpRetryOptions(
    attempts=5,  # Maximum retry attempts
    exp_base=7,  # Delay multiplier
    initial_delay=1, # Initial delay before first retry (in seconds)
    http_status_codes=[429, 500, 503, 504] # Retry on these HTTP errors
)
root_agent = Agent(
    name="helpful_assistant",
    model=Gemini(
        model="gemini-2.5-flash-lite",
        retry_options=retry_config
    ),
    description="A simple agent that can answer general questions.",
    instruction="You are a helpful assistant. Use Google Search for current info or if unsure.",
    tools=[google_search],
)

print("✅ Root Agent defined.")
runner = InMemoryRunner(agent=root_agent)

print("✅ Runner created.")

# Wrap async operations in an async main function
async def main():
    print("\n--- Running Agent Queries ---\n")
    
    try:
        response = await runner.run_debug(
            "What is Agent Development Kit from Google? What languages is the SDK available in?"
        )
        print(f"Response 1:\n{response}\n")
    except Exception as e:
        print(f"❌ Query 1 Error: {str(e)[:200]}...")
    
    try:
        response = await runner.run_debug("What's the weather in London?")
        print(f"Response 2:\n{response}\n")
    except Exception as e:
        print(f"❌ Query 2 Error: {str(e)[:200]}...")

# Run the async main function
if __name__ == "__main__":
    try:
        asyncio.run(main())
    except Exception as e:
        print(f"❌ Fatal Error: {e}")