# DAY 3 - PART 2 
import os
import asyncio
#  SET YOUR API KEY HERE
API_KEY = "YOUR_API_KEY_HERE"
os.environ["GOOGLE_API_KEY"] = API_KEY
# Import ADK components
from google.adk.agents import LlmAgent
from google.adk.models.google_llm import Gemini
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.adk.memory import InMemoryMemoryService
from google.adk.tools import load_memory, preload_memory
from google.genai import types


# -------------------------------------------------------
# Helper function to run a conversation
# -------------------------------------------------------
async def run_session(runner_instance, user_queries, session_id="default"):
    print(f"\n### Session: {session_id}")

    # Create or retrieve session
    try:
        session = await session_service.create_session(
            app_name=APP_NAME, user_id=USER_ID, session_id=session_id
        )
    except:
        session = await session_service.get_session(
            app_name=APP_NAME, user_id=USER_ID, session_id=session_id
        )

    if isinstance(user_queries, str):
        user_queries = [user_queries]

    for query in user_queries:
        print(f"\nUser > {query}")
        query_content = types.Content(role="user", parts=[types.Part(text=query)])

        async for event in runner_instance.run_async(
            user_id=USER_ID, session_id=session.id, new_message=query_content
        ):
            if event.is_final_response() and event.content and event.content.parts:
                text = event.content.parts[0].text
                if text:
                    print(f"Model: > {text}")


# -------------------------------------------------------
# MAIN FUNCTION
# -------------------------------------------------------
async def main():

    # Retry setup
    retry_config = types.HttpRetryOptions(
        attempts=5,
        exp_base=7,
        initial_delay=1,
        http_status_codes=[429, 500, 503, 504],
    )

    # Memory + Session
    global session_service, memory_service, APP_NAME, USER_ID
    memory_service = InMemoryMemoryService()
    session_service = InMemorySessionService()

    APP_NAME = "MemoryDemoApp"
    USER_ID = "demo_user"

    # Agent 1 (no memory tools yet)
    user_agent = LlmAgent(
        model=Gemini(model="gemini-2.5-flash-lite", retry_options=retry_config),
        name="MemoryDemoAgent",
        instruction="Answer user questions in simple words.",
    )

    runner = Runner(
        agent=user_agent,
        app_name=APP_NAME,
        session_service=session_service,
        memory_service=memory_service,
    )

    # ---- Conversation 1 -------
    await run_session(
        runner,
        "My favorite color is blue-green. Can you write a Haiku about it?",
        "conversation-01",
    )

    # Save session → memory
    session = await session_service.get_session(
        app_name=APP_NAME, user_id=USER_ID, session_id="conversation-01"
    )
    await memory_service.add_session_to_memory(session)

    print("\n✅ First session added to memory!")

    # ---- Agent with load_memory ----
    user_agent = LlmAgent(
        model=Gemini(model="gemini-2.5-flash-lite", retry_options=retry_config),
        name="MemoryDemoAgent",
        instruction="Use load_memory when needed.",
        tools=[load_memory],
    )

    runner = Runner(
        agent=user_agent,
        app_name=APP_NAME,
        session_service=session_service,
        memory_service=memory_service,
    )

    await run_session(runner, "What is my favorite color?", "color-test")

    # ---- Birthday example ----
    await run_session(runner, "My birthday is on March 15th.", "birthday-session-01")

    birthday_session = await session_service.get_session(
        app_name=APP_NAME, user_id=USER_ID, session_id="birthday-session-01"
    )
    await memory_service.add_session_to_memory(birthday_session)

    print("✅ Birthday saved to memory!")

    await run_session(
        runner, "When is my birthday?", "birthday-session-02"
    )

    # ---- Auto-save callback ----
    async def auto_save_to_memory(callback_context):
        await callback_context._invocation_context.memory_service.add_session_to_memory(
            callback_context._invocation_context.session
        )

    auto_memory_agent = LlmAgent(
        model=Gemini(model="gemini-2.5-flash-lite", retry_options=retry_config),
        name="AutoMemoryAgent",
        instruction="Answer user questions.",
        tools=[preload_memory],
        after_agent_callback=auto_save_to_memory,
    )

    auto_runner = Runner(
        agent=auto_memory_agent,
        app_name=APP_NAME,
        session_service=session_service,
        memory_service=memory_service,
    )

    await run_session(
        auto_runner,
        "I gifted a new toy to my nephew!",
        "auto-save-test",
    )

    await run_session(
        auto_runner,
        "What did I gift my nephew?",
        "auto-save-test-2",
    )


# -------------------------------------------------------
# RUN MAIN
# -------------------------------------------------------
if __name__ == "__main__":
    asyncio.run(main())
