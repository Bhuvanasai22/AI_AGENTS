# 1. Install Google ADK (Agent Development Kit)

# 2. Set API Key
import os
os.environ["GOOGLE_API_KEY"] = "YOUR_GOOGLE_API_HERE" # paste your key from Google AI Studio

# 3. Import ADK Components
from google.genai import types
from google.adk.agents import LlmAgent
from google.adk.models.google_llm import Gemini
from google.adk.runners import InMemoryRunner
from google.adk.sessions import InMemorySessionService
from google.adk.tools import google_search, AgentTool, ToolContext
from google.adk.code_executors import BuiltInCodeExecutor

# 4. Helper function to see code and result
def show_python_code_and_result(response):
    for i in range(len(response)):
        if (response[i].content.parts and response[i].content.parts[0] and
            response[i].content.parts[0].function_response and
            response[i].content.parts[0].function_response.response):
            response_code = response[i].content.parts[0].function_response.response
            if "result" in response_code and response_code["result"] != "```":
                if "tool_code" in response_code["result"]:
                    print("Generated Python Code >> ", response_code["result"].replace("tool_code", ""))
                else:
                    print("Generated Python Response >> ", response_code["result"])
    print("✅ Helper functions defined.")

# 5. Retry options for errors/timeouts
retry_config = types.HttpRetryOptions(
    attempts=5,
    exp_base=7,
    initial_delay=1,
    http_status_codes=[429, 500, 503, 504]
)

# 6. Fee Lookup Tool
def get_fee_for_payment_method(method: str) -> dict:
    fee_database = {
        "platinum credit card": 0.02,
        "gold debit card": 0.035,
        "bank transfer": 0.01,
    }
    fee = fee_database.get(method.lower())
    if fee is not None:
        return {"status": "success", "fee_percentage": fee}
    else:
        return {"status": "error", "error_message": f"Payment method '{method}' not found"}

# 7. Exchange Rate Tool
def get_exchange_rate(base_currency: str, target_currency: str) -> dict:
    rate_database = {
        "usd": {
            "eur": 0.93,
            "jpy": 157.50,
            "inr": 83.58,
        }
    }
    base = base_currency.lower()
    target = target_currency.lower()
    rate = rate_database.get(base, {}).get(target)
    if rate is not None:
        return {"status": "success", "rate": rate}
    else:
        return {"status": "error", "error_message": f"Unsupported currency pair: {base_currency}/{target_currency}"}

# 8. Create the Currency Agent
currency_agent = LlmAgent(
    name="currency_agent",
    model=Gemini(model="gemini-2.5-flash-lite", retry_options=retry_config),
    instruction="""You are a smart currency conversion assistant.
    For currency conversion requests:
    1. Use `get_fee_for_payment_method()` for transaction fees
    2. Use `get_exchange_rate()` for conversion rates
    3. Check "status" in tool responses for errors
    4. Calculate final amount after fees and explain with breakdown""",
    tools=[get_fee_for_payment_method, get_exchange_rate],
)

# 9. (Optional) Sample Test
print(get_fee_for_payment_method("platinum credit card"))
print(get_exchange_rate("USD", "INR"))
