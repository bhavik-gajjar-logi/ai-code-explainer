import tkinter as tk
from tkinter import ttk, scrolledtext
import requests
import threading
from dotenv import load_dotenv
import os

# =========================
# CONFIG
# =========================
# load_dotenv()
import sys
from dotenv import load_dotenv

def load_env():
    if getattr(sys, 'frozen', False):
        # Running in EXE
        base_path = os.path.dirname(sys.executable)
    else:
        # Running in Python
        base_path = os.path.dirname(__file__)

    env_path = os.path.join(base_path, ".env")
    load_dotenv(env_path)

load_env()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"

MODEL = "llama-3.3-70b-versatile"

# =========================
# AI FUNCTION
# =========================
def explain_code(code, output_box, status_label):
    status_label.config(text="Thinking...", foreground="orange")

    headers = {
        "Authorization": f"Bearer {GROQ_API_KEY}",
        "Content-Type": "application/json"
    }

    prompt = f"""
You are a senior software engineer.

Analyze the following code and provide:
1. Explanation (simple)
2. Issues / Bugs
3. Improvements

Code:
{code}
"""

    data = {
        "model": MODEL,
        "messages": [
            {"role": "user", "content": prompt}
        ]
    }

    try:
        response = requests.post(GROQ_URL, headers=headers, json=data)
        print("Status:", response.status_code)
        print("Response:", response.text)

        result = response.json()

        answer = result["choices"][0]["message"]["content"]

        output_box.delete("1.0", tk.END)
        output_box.insert(tk.END, answer)

        status_label.config(text="Done", foreground="green")

    except Exception as e:
        output_box.delete("1.0", tk.END)
        output_box.insert(tk.END, f"Error: {str(e)}")
        status_label.config(text="Error", foreground="red")

# =========================
# THREAD WRAPPER
# =========================
def run_ai(input_box, output_box, status_label):
    code = input_box.get("1.0", tk.END).strip()

    if not code:
        status_label.config(text="Enter code first", foreground="red")
        return

    thread = threading.Thread(
        target=explain_code,
        args=(code, output_box, status_label),
        daemon=True
    )
    thread.start()

# =========================
# GUI
# =========================
def create_gui():
    root = tk.Tk()
    root.title("AI Code Explainer (Groq)")
    root.geometry("900x650")
    root.configure(bg="#f5f5f5")

    # =========================
    # STYLES
    # =========================
    style = ttk.Style()
    style.theme_use("default")

    # Fonts
    TITLE_FONT = ("Segoe UI", 16, "bold")
    LABEL_FONT = ("Segoe UI", 11)
    TEXT_FONT = ("Consolas", 10)  # Best for code

    # =========================
    # TITLE
    # =========================
    ttk.Label(
        root,
        text="🧠 AI Code Explainer",
        font=TITLE_FONT,
        background="#f5f5f5"
    ).pack(pady=(15, 10))

    # =========================
    # INPUT LABEL
    # =========================
    ttk.Label(
        root,
        text="Paste Your Code:",
        font=LABEL_FONT,
        background="#f5f5f5"
    ).pack(anchor="w", padx=15)

    # INPUT BOX
    input_box = scrolledtext.ScrolledText(
        root,
        height=12,
        font=TEXT_FONT,
        padx=10,
        pady=10
    )
    input_box.pack(fill="both", padx=15, pady=5)

    # =========================
    # BUTTON
    # =========================
    btn = ttk.Button(
        root,
        text="🚀 Explain Code",
        command=lambda: run_ai(input_box, output_box, status_label)
    )
    btn.pack(pady=10)

    # =========================
    # STATUS
    # =========================
    status_label = ttk.Label(
        root,
        text="Idle",
        font=("Segoe UI", 10),
        foreground="blue",
        background="#f5f5f5"
    )
    status_label.pack()

    # =========================
    # OUTPUT LABEL
    # =========================
    ttk.Label(
        root,
        text="AI Explanation:",
        font=LABEL_FONT,
        background="#f5f5f5"
    ).pack(anchor="w", padx=15, pady=(10, 0))

    # OUTPUT BOX
    output_box = scrolledtext.ScrolledText(
        root,
        height=15,
        font=("Segoe UI", 10),
        padx=10,
        pady=10,
        wrap=tk.WORD
    )
    output_box.pack(fill="both", expand=True, padx=15, pady=5)

    root.mainloop()

# =========================
# MAIN
# =========================
if __name__ == "__main__":
    create_gui()
