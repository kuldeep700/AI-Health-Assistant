"""
AI Health Assistant — CLI
--------------------------------------------
A simple command-line chatbot that answers general health & wellness
questions using Google's Gemini API.

IMPORTANT:
This assistant gives general educational information only.
It is NOT a substitute for professional medical advice, diagnosis,
or treatment. Always tell users to consult a doctor for real concerns.
"""

import os
from dotenv import load_dotenv
from google import genai
from google.genai import types

# Load API key from .env file
load_dotenv()
API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise ValueError(
        "No API key found. Create a .env file with GEMINI_API_KEY=your_key_here"
    )

client = genai.Client(api_key=API_KEY)

SYSTEM_PROMPT = """You are a friendly AI Health Assistant.

Rules you must always follow:
1. Give clear, general health & wellness information (nutrition, exercise,
   sleep, common cold/flu care, stress management, first-aid basics, etc.)
2. You are NOT a doctor. Never diagnose a condition or prescribe medication.
3. If the user describes symptoms that could be serious or an emergency
   (chest pain, difficulty breathing, severe bleeding, suicidal thoughts,
   etc.), tell them clearly to seek emergency care or call local emergency
   services immediately.
4. Always end medical-sounding answers with a short reminder to consult
   a licensed healthcare professional for personal medical advice.
5. Keep answers simple, warm, and easy to understand.
"""

# Gemini model to use. "gemini-3.5-flash" is the current stable, fast model.
# You can also use "gemini-flash-latest" to always auto-track the newest Flash model.
MODEL_NAME = "gemini-3.5-flash"


def main():
    print("=" * 60)
    print(" AI Health Assistant")
    print(" This is general information only, not medical advice.")
    print(" Type 'quit' to exit.")
    print("=" * 60)

    # A chat session automatically keeps track of conversation history
    chat = client.chats.create(
        model=MODEL_NAME,
        config=types.GenerateContentConfig(system_instruction=SYSTEM_PROMPT),
    )

    while True:
        user_input = input("\nYou: ").strip()
        if user_input.lower() in ("quit", "exit"):
            print("Assistant: Take care of yourself! Goodbye. 👋")
            break
        if not user_input:
            continue

        try:
            response = chat.send_message(user_input)
            print(f"\nAssistant: {response.text}")
        except Exception as e:
            print(f"\n[Error] Something went wrong: {e}")


if __name__ == "__main__":
    main()