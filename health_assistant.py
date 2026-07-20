"""
AI Health Assistant
--------------------------------------------
A simple desktop chat window that answers general health & wellness
questions using Google's Gemini API.

IMPORTANT:
This assistant gives general educational information only.
It is NOT a substitute for professional medical advice, diagnosis,
or treatment. Always tell users to consult a doctor for real concerns.
"""

import os
import threading
import tkinter as tk
from tkinter import scrolledtext, messagebox
from dotenv import load_dotenv
from google import genai
from google.genai import types

# ---------- Setup ----------
load_dotenv()
API_KEY = os.getenv("GEMINI_API_KEY")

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

# "gemini-3.5-flash" is the current stable, fast model.
# You can also use "gemini-flash-latest" to always auto-track the newest Flash model.
MODEL_NAME = "gemini-3.5-flash"

client = None
chat_session = None
if API_KEY:
    client = genai.Client(api_key=API_KEY)
    chat_session = client.chats.create(
        model=MODEL_NAME,
        config=types.GenerateContentConfig(system_instruction=SYSTEM_PROMPT),
    )


# ---------- Core logic ----------
def get_ai_reply(user_message: str) -> str:
    response = chat_session.send_message(user_message)
    return response.text


# ---------- GUI ----------
class HealthAssistantApp:
    def __init__(self, root):
        self.root = root
        root.title("AI Health Assistant")
        root.geometry("560x650")
        root.configure(bg="#f2f6f7")

        # Header
        header = tk.Frame(root, bg="#1a73e8", height=60)
        header.pack(fill="x")
        tk.Label(
            header,
            text="🩺  AI Health Assistant",
            font=("Segoe UI", 16, "bold"),
            bg="#1a73e8",
            fg="white",
        ).pack(pady=14)

        # Disclaimer banner
        tk.Label(
            root,
            text="General wellness information only — not a substitute for medical advice.",
            font=("Segoe UI", 9),
            bg="#fff3cd",
            fg="#7a5c00",
            wraplength=540,
            pady=6,
        ).pack(fill="x")

        # Chat display
        self.chat_area = scrolledtext.ScrolledText(
            root,
            wrap=tk.WORD,
            state="disabled",
            font=("Segoe UI", 10),
            bg="white",
            padx=10,
            pady=10,
        )
        self.chat_area.pack(fill="both", expand=True, padx=10, pady=10)
        self.chat_area.tag_config("user", foreground="#1a5276", font=("Segoe UI", 10, "bold"))
        self.chat_area.tag_config("assistant", foreground="#1a73e8", font=("Segoe UI", 10, "bold"))
        self.chat_area.tag_config("body", foreground="black")
        self.chat_area.tag_config("error", foreground="red")

        # Input row
        input_frame = tk.Frame(root, bg="#f2f6f7")
        input_frame.pack(fill="x", padx=10, pady=(0, 10))

        self.entry = tk.Entry(input_frame, font=("Segoe UI", 11))
        self.entry.pack(side="left", fill="x", expand=True, ipady=8, padx=(0, 8))
        self.entry.bind("<Return>", lambda event: self.send_message())
        self.entry.focus()

        self.send_btn = tk.Button(
            input_frame,
            text="Send",
            font=("Segoe UI", 10, "bold"),
            bg="#1a73e8",
            fg="white",
            activebackground="#1558b0",
            relief="flat",
            padx=16,
            command=self.send_message,
        )
        self.send_btn.pack(side="right")

        self.append_message(
            "assistant",
            "Hi! I'm your AI Health Assistant. Ask me anything "
            "about nutrition, sleep, exercise, or general wellness. 😊",
        )

        if not API_KEY:
            messagebox.showerror(
                "Missing API Key",
                "No GEMINI_API_KEY found.\n\n"
                "Create a .env file in this folder with:\n"
                "GEMINI_API_KEY=your_key_here",
            )

    def append_message(self, sender: str, text: str):
        self.chat_area.configure(state="normal")
        label = "You" if sender == "user" else "Assistant"
        tag = "user" if sender == "user" else "assistant"
        self.chat_area.insert(tk.END, f"{label}: ", tag)
        self.chat_area.insert(tk.END, f"{text}\n\n", "body")
        self.chat_area.configure(state="disabled")
        self.chat_area.see(tk.END)

    def append_error(self, text: str):
        self.chat_area.configure(state="normal")
        self.chat_area.insert(tk.END, f"Error: {text}\n\n", "error")
        self.chat_area.configure(state="disabled")
        self.chat_area.see(tk.END)

    def send_message(self):
        user_text = self.entry.get().strip()
        if not user_text:
            return
        if not client:
            self.append_error("No API key configured. Add one to your .env file and restart.")
            return

        self.append_message("user", user_text)
        self.entry.delete(0, tk.END)
        self.send_btn.config(state="disabled", text="Thinking...")

        # Run the API call in a background thread so the GUI doesn't freeze
        threading.Thread(target=self._get_reply_thread, args=(user_text,), daemon=True).start()

    def _get_reply_thread(self, user_text: str):
        try:
            reply = get_ai_reply(user_text)
            self.root.after(0, lambda: self.append_message("assistant", reply))
        except Exception as e:
            error_text = str(e)  # capture the message now, before 'e' is cleared
            self.root.after(0, lambda: self.append_error(error_text))
        finally:
            self.root.after(0, lambda: self.send_btn.config(state="normal", text="Send"))


if __name__ == "__main__":
    root = tk.Tk()
    app = HealthAssistantApp(root)
    root.mainloop()