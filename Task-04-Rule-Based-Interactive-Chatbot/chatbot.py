
import json
import re
import random
from pathlib import Path

# ==========================================
# LOAD FAQ DATA
# ==========================================

BASE_DIR = Path(__file__).resolve().parent
FAQ_FILE = BASE_DIR / "faq.json"


def load_faq():

    try:
        with open(FAQ_FILE, "r", encoding="utf-8") as file:
            return json.load(file)

    except FileNotFoundError:
        raise FileNotFoundError("faq.json was not found.")

    except json.JSONDecodeError:
        raise ValueError("faq.json contains invalid JSON.")


FAQ_DATA = load_faq()


# ==========================================
# NORMALIZE USER INPUT
# ==========================================

def normalize_text(text):

    text = text.lower().strip()

    text = re.sub(r"[^\w\s]", " ", text)

    text = re.sub(r"\s+", " ", text)

    return text


# ==========================================
# GREETING RECOGNITION
# ==========================================

def is_greeting(message):

    greetings = FAQ_DATA.get("greetings", [])

    normalized = normalize_text(message)

    for greeting in greetings:

        greeting = normalize_text(greeting)

        if re.search(
            rf"\b{re.escape(greeting)}\b",
            normalized
        ):
            return True

    return False


# ==========================================
# EXIT COMMAND RECOGNITION
# ==========================================

def is_exit_command(message):

    normalized = normalize_text(message)

    return normalized in ["bye", "exit", "quit", "goodbye"]


# ==========================================
# INTENT MATCHING
# ==========================================

def identify_intents(message):

    normalized = normalize_text(message)

    matched_intents = []

    intents = FAQ_DATA.get("intents", {})

    for intent_name, intent_data in intents.items():

        matched = False

        # Keyword matching
        for keyword in intent_data.get("keywords", []):

            keyword = normalize_text(keyword)

            if re.search(
                rf"\b{re.escape(keyword)}\b",
                normalized
            ):
                matched = True
                break

        # Regular expression matching
        if not matched:

            for pattern in intent_data.get("patterns", []):

                if re.search(pattern, normalized):
                    matched = True
                    break

        if matched:
            matched_intents.append(intent_name)

    return matched_intents


# ==========================================
# GENERATE RESPONSE
# ==========================================

def generate_response(message):

    normalized = normalize_text(message)

    if not normalized:
        return "Please type a message so I can help you."

    if is_exit_command(message):
        return "Goodbye! Thank you for chatting with ChatSphere. Have a great day!"

    if is_greeting(message):

        return (
            "Hello! 👋 Welcome to ChatSphere. "
            "How can I help you today? "
            "You can ask about business hours, project submission, "
            "internships, certificates, or support."
        )

    matched_intents = identify_intents(message)

    if matched_intents:

        responses = []

        for intent in matched_intents:

            answer = FAQ_DATA["intents"][intent]["answer"]

            responses.append(answer)

        if len(responses) == 1:
            return responses[0]

        return "\n\n".join(
            f"• {answer}" for answer in responses
        )

    fallback_messages = FAQ_DATA.get(
        "fallback",
        ["Sorry, I couldn't understand your question."]
    )

    return random.choice(fallback_messages)


# ==========================================
# TERMINAL CHATBOT
# ==========================================

def start_chatbot():

    print("\n" + "=" * 55)
    print("              CHATSPHERE ASSISTANT")
    print("=" * 55)

    print("Hello! Welcome to ChatSphere.")
    print("Ask me about internships, certificates, projects,")
    print("business hours, or support.")
    print("Type 'bye', 'exit', or 'quit' to end the chat.")

    while True:

        user_message = input("\nYou: ").strip()

        if is_exit_command(user_message):

            print("\nBot:", generate_response(user_message))
            break

        response = generate_response(user_message)

        print("\nBot:", response)


if __name__ == "__main__":
    start_chatbot()
