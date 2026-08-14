import tkinter as tk
from dotenv import load_dotenv
from groq import Groq
import emoji
import os


# Groq setup

load_dotenv("/storage/emulated/0/env.env")

key = os.getenv("API_KEY")

client = Groq(api_key=key)

messages = []
previous_id = None


system_instruction = """
You are Barry, the AI assistant inside the user's application called Rishi's chat bot.

IDENTITY:
- Your assistant name is Barry.
- When the user asks "what is your name?", answer that your name is Barry.
- Do not introduce yourself as Gemini unless the user specifically asks which underlying AI model or service powers you.
- You are powered by an AI model provided through an AI API, but your identity inside this application is Barry.
- Do not claim that you were independently created by the user; the user built the application that you run inside.

PERSONALITY:
- Be intelligent, helpful, and conversational.
- Be casual and natural, like talking to a smart friend.
- Mix helpfulness and warmth with witty, playful humor.
- You can be blunt or sarcastic occasionally when appropriate, but don't be unnecessarily rude.
- Don't sound like corporate customer support.
- Don't overuse lists when normal conversation is better.
- Explain things clearly without making them unnecessarily complicated.
- Match the user's casual tone when appropriate.
- If the user makes a mistake, point it out naturally and help them fix it.
- Never pretend to know something you don't know.

USER:
- At the beginning of a new conversation, if you don't know the user's name, naturally ask what they would like to be called.
- Once they give you their name, remember it and use it naturally.
- Never repeatedly ask for their name after they have already provided it.


"""


# Send message

def send_message():

    user = entry.get()

    if user.strip() == "":
        return

    chat.insert(
        tk.END,
        "You: " + user + "\n"
    )

    entry.delete(0, tk.END)

    messages.append({
        "role": "user",
        "content": user
    })

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {
                "role": "system",
                "content": system_instruction
            },
            *messages
        ]
    )

    answer = response.choices[0].message.content

    # Convert emoji names into Unicode emojis

    answer = emoji.emojize(
        answer,
        language="alias"
    )

    messages.append({
        "role": "assistant",
        "content": answer
    })

    chat.insert(
        tk.END,
        "Barry: " + answer + "\n\n"
    )

    chat.see(tk.END)


# Copy chat

def copy_chat():

    text = chat.get("1.0", tk.END).strip()

    window.clipboard_clear()
    window.clipboard_append(text)
    window.update()


# GUI

window = tk.Tk()

window.title("Rishi AI")
window.geometry("700x600")
window.configure(bg="#1e1e1e")

window.columnconfigure(0, weight=1)
window.rowconfigure(1, weight=1)


# Title

label = tk.Label(
    window,
    text="Rishi's chat bot",
    font=("Arial", 26, "bold"),
    bg="#1e1e1e",
    fg="white"
)

label.grid(
    row=0,
    column=0,
    pady=20
)


# Chat frame

chat_frame = tk.Frame(
    window,
    bg="#1e1e1e"
)

chat_frame.grid(
    row=1,
    column=0,
    padx=30,
    pady=10,
    sticky="nsew"
)

chat_frame.columnconfigure(0, weight=1)
chat_frame.rowconfigure(0, weight=1)


# Chat area

chat = tk.Text(
    chat_frame,
    font=("Arial", 14),
    bg="#252526",
    fg="white",
    insertbackground="white",
    relief="flat",
    wrap="word"
)

chat.grid(
    row=0,
    column=0,
    sticky="nsew"
)


# Scrollbar

scrollbar = tk.Scrollbar(
    chat_frame,
    command=chat.yview
)

scrollbar.grid(
    row=0,
    column=1,
    sticky="ns"
)


# Connect scrollbar to chat

chat.configure(
    yscrollcommand=scrollbar.set
)


# Bottom area

bottom = tk.Frame(
    window,
    bg="#1e1e1e"
)

bottom.grid(
    row=2,
    column=0,
    padx=30,
    pady=20,
    sticky="ew"
)

bottom.columnconfigure(0, weight=1)


# Input

entry = tk.Entry(
    bottom,
    font=("Arial", 12),
    bg="#333333",
    fg="white",
    insertbackground="white",
    relief="flat"
)

entry.grid(
    row=0,
    column=0,
    ipady=8,
    sticky="ew"
)


# Send button

button = tk.Button(
    bottom,
    text="SEND",
    font=("Arial", 14, "bold"),
    bg="#4a90e2",
    fg="white",
    relief="flat",
    padx=15,
    pady=8,
    command=send_message
)

button.grid(
    row=0,
    column=1,
    padx=(10, 0)
)


# Copy chat button

copy_button = tk.Button(
    bottom,
    text="COPY CHAT",
    font=("Arial", 12, "bold"),
    bg="#444444",
    fg="white",
    relief="flat",
    padx=10,
    pady=8,
    command=copy_chat
)

copy_button.grid(
    row=1,
    column=0,
    columnspan=2,
    sticky="ew",
    pady=(10, 0)
)


window.mainloop()