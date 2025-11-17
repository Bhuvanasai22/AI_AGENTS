import os
from google.genai import Client
# 🔥 HARD-CODE YOUR GEMINI API KEY HERE
API_KEY = "YOUR_API_KEY_HERE"
# Initialize Gemini Client
client = Client(api_key=API_KEY)
print("✅ Gemini API key loaded successfully!")
print("======================================")
# -----------------------------------------------------
# 1) TEXT GENERATION EXAMPLE
# -----------------------------------------------------
def chat_example():
    print("\n💬 Chat Example:")

    response = client.models.generate_content(
        model="gemini-2.0-flash",
        contents="Explain AI in simple words."
    )

    print(response.text)


# -----------------------------------------------------
# 2) MULTI-TURN CHAT EXAMPLE (LATEST SDK)
# -----------------------------------------------------
def multi_turn_example():
    print("\n💬 Multi-turn Chat Example:")

    # Create a chat session
    chat = client.chats.create(model="gemini-2.0-flash")

    # First message
    chat.send_message("Hi! My name is Sam.")

    # Second message in same session
    reply = chat.send_message("What is my name?")

    print(reply.text)


# -----------------------------------------------------
# MAIN ENTRY
# -----------------------------------------------------
if __name__ == "__main__":
    chat_example()
    multi_turn_example()

    print("\n🎉 All Gemini API tests completed successfully!")
