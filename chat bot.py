import tkinter as tk
from dotenv import load_dotenv
from groq import Groq
import os
import json


# Groq setup

load_dotenv("/storage/emulated/0/env.env")

key = os.getenv("API_KEY")

client = Groq(api_key=key)

messages = []


# Barry's instructions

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

EMOTICONS:
- Do not use Unicode emojis.
- Use text-based emoticons such as :) :D ;) :P :( :/ and <3 when appropriate.
- You may use a wide variety of text emoticons and kaomoji.
- Do not limit yourself to only the examples given in these instructions.
- Keep emoticons natural and don't overuse them.
"""


# File locations

MEMORY_FILE = "/storage/emulated/0/barry_memory.json"
CONVERSATIONS_FILE = "/storage/emulated/0/barry_convo.json"


# Load conversations

def load_conversations():

    if not os.path.exists(CONVERSATIONS_FILE):
        return []

    try:

        with open(
            CONVERSATIONS_FILE,
            "r",
            encoding="utf-8"
        ) as file:

            data = json.load(file)

        if isinstance(data, list):
            return data

    except Exception as error:

        print("Conversation load error:", error)

    return []


# Save current conversation

def save_conversation():

    if not messages:
        return

    try:

        conversations = load_conversations()

        conversations.append({
            "messages": messages.copy()
        })

        with open(
            CONVERSATIONS_FILE,
            "w",
            encoding="utf-8"
        ) as file:

            json.dump(
                conversations,
                file,
                indent=4,
                ensure_ascii=False
            )

        print("Conversation saved successfully.")

    except Exception as error:

        print("Conversation save error:", error)


# Start a new conversation

def new_conversation():

    global messages

    save_conversation()

    messages = []

    chat.delete(
        "1.0",
        tk.END
    )

    chat.insert(
        tk.END,
        "Barry: New conversation started. :)\n\n"
    )

    entry.focus()


# Load memory

def load_memory():

    if not os.path.exists(MEMORY_FILE):
        return []

    try:

        with open(
            MEMORY_FILE,
            "r",
            encoding="utf-8"
        ) as file:

            data = json.load(file)

        if isinstance(data, list):
            return data

    except Exception as error:

        print("Memory load error:", error)

    return []


# Save memory

def save_memory():

    try:

        with open(
            MEMORY_FILE,
            "w",
            encoding="utf-8"
        ) as file:

            json.dump(
                memories,
                file,
                indent=4,
                ensure_ascii=False
            )

        print("Memory saved successfully.")

    except Exception as error:

        print("Memory save error:", error)


memories = load_memory()


# Handle memory commands

def handle_memory_command(user):

    text = user.strip()

    lower = text.lower()


    # Remember something

    if lower.startswith(
        ("remember that ", "remember ")
    ):

        if lower.startswith(
            "remember that "
        ):

            memory = text[
                len("remember that "):
            ].strip()

        else:

            memory = text[
                len("remember "):
            ].strip()

        if memory == "":

            return (
                "Tell me what you want me "
                "to remember. :)"
            )

        if memory not in memories:

            memories.append(memory)

            save_memory()

            return (
                "Got it. I'll remember that. :)"
            )

        return "I already remember that. :)"


    # Show memories

    if lower in (
        "what do you remember about me?",
        "what do you remember about me",
        "show my memories",
        "show memories"
    ):

        if not memories:

            return (
                "I don't have any saved "
                "memories yet. :)"
            )

        result = (
            "Here's what I remember:\n\n"
        )

        for memory in memories:

            result += (
                "- "
                + memory
                + "\n"
            )

        return result


    # Forget something

    if lower.startswith(
        ("forget that ", "forget ")
    ):

        if lower.startswith(
            "forget that "
        ):

            target = text[
                len("forget that "):
            ].strip()

        else:

            target = text[
                len("forget "):
            ].strip()

        for memory in memories:

            if memory.lower() == target.lower():

                memories.remove(memory)

                save_memory()

                return "Forgot it. :)"

        return "I couldn't find that memory."


    return None


# Send message

def send_message():

    user = entry.get()

    if user.strip() == "":
        return


    chat.insert(
        tk.END,
        "You: "
        + user
        + "\n"
    )

    entry.delete(
        0,
        tk.END
    )


    # Check memory commands

    memory_response = handle_memory_command(user)

    if memory_response is not None:

        chat.insert(
            tk.END,
            "Barry: "
            + memory_response
            + "\n\n"
        )

        chat.see(tk.END)

        return


    # Add user message

    messages.append({
        "role": "user",
        "content": user
    })


    # Add memory context

    memory_context = ""

    if memories:

        memory_context = (
            "\n\nIMPORTANT USER MEMORY:\n"
            + "\n".join(
                "- " + memory
                for memory in memories
            )
        )


    # Ask Groq

    try:

        response = client.chat.completions.create(

            model="llama-3.3-70b-versatile",

            messages=[
                {
                    "role": "system",
                    "content": (
                        system_instruction
                        + memory_context
                    )
                },
                *messages
            ]
        )

        answer = (
            response
            .choices[0]
            .message
            .content
        )

    except Exception as error:

        print(
            "Groq error:",
            error
        )

        answer = (
            "I couldn't reach the AI server "
            "right now. Check your internet "
            "connection and API key. :/"
        )


    # Save Barry's response

    messages.append({
        "role": "assistant",
        "content": answer
    })


    # Display Barry's response

    chat.insert(
        tk.END,
        "Barry: "
        + answer
        + "\n\n"
    )

    chat.see(tk.END)


# Open a saved conversation

def open_conversation(number):

    global messages

    conversations = load_conversations()

    if number < 0 or number >= len(conversations):
        return

    messages = conversations[
        number
    ]["messages"].copy()

    chat.delete(
        "1.0",
        tk.END
    )

    for message in messages:

        role = message["role"]

        content = message["content"]

        if role == "user":

            chat.insert(
                tk.END,
                "You: "
                + content
                + "\n"
            )

        elif role == "assistant":

            chat.insert(
                tk.END,
                "Barry: "
                + content
                + "\n\n"
            )

    chat.see(tk.END)

    entry.focus()


# Delete a saved conversation

def delete_conversation(number):

    conversations = load_conversations()

    if number < 0 or number >= len(conversations):
        return

    del conversations[number]

    try:

        with open(
            CONVERSATIONS_FILE,
            "w",
            encoding="utf-8"
        ) as file:

            json.dump(
                conversations,
                file,
                indent=4,
                ensure_ascii=False
            )

        print(
            "Conversation deleted successfully."
        )

    except Exception as error:

        print(
            "Conversation delete error:",
            error
        )


# Show conversation history

def show_conversations():

    conversations = load_conversations()

    history_window = tk.Toplevel(window)

    history_window.title(
        "Conversation History"
    )

    screen_width = (
        history_window
        .winfo_screenwidth()
    )

    screen_height = (
        history_window
        .winfo_screenheight()
    )

    history_window.geometry(
        str(int(screen_width * 0.6))
        + "x"
        + str(int(screen_height * 0.85))
    )

    history_window.configure(
        bg="#1e1e1e"
    )


    # Title

    title = tk.Label(
        history_window,
        text="Convo History",
        font=("Arial", 20, "bold"),
        bg="#1e1e1e",
        fg="white",
        wraplength=400,
        justify="center"
    )

    title.pack(
        pady=20
    )


    # Conversation list

    conversation_list = tk.Listbox(
        history_window,
        font=("Arial", 16),
        bg="#252526",
        fg="white",
        selectbackground="#4a90e2",
        relief="flat",
        activestyle="none"
    )

    conversation_list.pack(
        padx=30,
        pady=10,
        fill="both",
        expand=True
    )


    # Add conversations

    if not conversations:

        conversation_list.insert(
            tk.END,
            "No saved conversations yet. :)"
        )

    else:

        for number, conversation in enumerate(
            conversations,
            start=1
        ):

            message_count = len(
                conversation["messages"]
            )

            conversation_list.insert(
                tk.END,
                "Conversation "
                + str(number)
                + " ("
                + str(message_count)
                + " messages)"
            )


    # Open selected conversation

    def open_selected():

        selection = (
            conversation_list
            .curselection()
        )

        if not selection:
            return

        selected_number = selection[0]

        open_conversation(
            selected_number
        )

        history_window.destroy()


    # Delete selected conversation

    def delete_selected():

        selection = (
            conversation_list
            .curselection()
        )

        if not selection:
            return

        selected_number = selection[0]

        delete_conversation(
            selected_number
        )

        history_window.destroy()

        show_conversations()


    # Buttons

    action_frame = tk.Frame(
        history_window,
        bg="#1e1e1e"
    )

    action_frame.pack(
        padx=30,
        pady=(10, 25),
        fill="x"
    )


    action_frame.columnconfigure(
        0,
        weight=1
    )

    action_frame.columnconfigure(
        1,
        weight=1
    )
    

    action_frame.columnconfigure(
        0,
        weight=1
    )

    # Open button

    open_button = tk.Button(
        action_frame,
        text="OPEN CONVO",
        font=("Arial", 12, "bold"),
        bg="#4a90e2",
        fg="white",
        relief="flat",
        padx=10,
        pady=8,
        justify="center",
        command=open_selected
    )

    open_button.grid(
        row=0,
        column=0,
        sticky="ew",
        pady=(0, 5)
    )


    # Delete button

    delete_button = tk.Button(
        action_frame,
        text="DELETE CONVO",
        font=("Arial", 12, "bold"),
        bg="#8b3a3a",
        fg="white",
        relief="flat",
        padx=10,
        pady=8,        
        justify="center",
        command=delete_selected
    )

    delete_button.grid(
        row=1,
        column=0,
        sticky="ew",
        pady=(5, 0)
    )
# Copy chat

def copy_chat():

    text = chat.get(
        "1.0",
        tk.END
    ).strip()

    window.clipboard_clear()

    window.clipboard_append(
        text
    )

    window.update()


# Create window

window = tk.Tk()

window.title(
    "Rishi AI"
)

window.geometry(
    "700x600"
)

window.configure(
    bg="#1e1e1e"
)

window.columnconfigure(
    0,
    weight=1
)

window.rowconfigure(
    1,
    weight=1
)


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

chat_frame.columnconfigure(
    0,
    weight=1
)

chat_frame.rowconfigure(
    0,
    weight=1
)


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
    padx=25,
    pady=15,
    sticky="ew"
)

bottom.columnconfigure(
    0,
    weight=1
)


# Input area

input_frame = tk.Frame(
    bottom,
    bg="#333333",
    highlightthickness=1,
    highlightbackground="#444444"
)

input_frame.grid(
    row=0,
    column=0,
    sticky="ew"
)

input_frame.columnconfigure(
    0,
    weight=1
)


# Text entry

entry = tk.Entry(
    input_frame,
    font=("Arial", 14),
    bg="#333333",
    fg="white",
    insertbackground="white",
    relief="flat",
    bd=0
)

entry.grid(
    row=0,
    column=0,
    padx=(18, 8),
    pady=10,
    ipady=7,
    sticky="ew"
)


# Send button

send_button = tk.Button(
    input_frame,
    text="➤",
    font=("Arial", 18, "bold"),
    bg="#4a90e2",
    fg="white",
    activebackground="#357abd",
    activeforeground="white",
    relief="flat",
    bd=0,
    padx=12,
    pady=5,
    command=send_message
)

send_button.grid(
    row=0,
    column=1,
    padx=(0, 8),
    pady=7
)


# Press Enter to send

entry.bind(
    "<Return>",
    lambda event: send_message()
)


# Button frame

button_frame = tk.Frame(
    bottom,
    bg="#1e1e1e"
)

button_frame.grid(
    row=1,
    column=0,
    sticky="ew",
    pady=(12, 0)
)

button_frame.columnconfigure(
    0,
    weight=1
)


# Copy chat button

copy_button = tk.Button(
    button_frame,
    text="COPY CHAT",
    font=("Arial", 11, "bold"),
    bg="#3a3a3a",
    fg="white",
    activebackground="#4a4a4a",
    activeforeground="white",
    relief="flat",
    bd=0,
    padx=10,
    pady=8,
    command=copy_chat
)

copy_button.grid(
    row=0,
    column=0,
    sticky="ew"
)


# New conversation button

new_chat_button = tk.Button(
    button_frame,
    text="NEW CONVERSATION",
    font=("Arial", 11, "bold"),
    bg="#3a3a3a",
    fg="white",
    activebackground="#4a4a4a",
    activeforeground="white",
    relief="flat",
    bd=0,
    padx=10,
    pady=8,
    command=new_conversation
)

new_chat_button.grid(
    row=1,
    column=0,
    pady=(8, 0),
    sticky="ew"
)


# Conversation history button

history_button = tk.Button(
    bottom,
    text="CONVERSATION HISTORY",
    font=("Arial", 11, "bold"),
    bg="#3a3a3a",
    fg="white",
    activebackground="#4a4a4a",
    activeforeground="white",
    relief="flat",
    bd=0,
    padx=10,
    pady=8,
    command=show_conversations
)

history_button.grid(
    row=2,
    column=0,
    pady=(8, 0),
    sticky="ew"
)



window.mainloop()