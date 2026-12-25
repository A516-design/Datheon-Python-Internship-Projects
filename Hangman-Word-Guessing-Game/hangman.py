
import tkinter as tk
from tkinter import messagebox
import random

# ==========================================
# HANGMAN - GRAPHICAL WORD GUESSING GAME
# ==========================================

# Colors
BG = "#15172B"
PANEL = "#222541"
ACCENT = "#8B7CFF"
WHITE = "#FFFFFF"
GREEN = "#39D98A"
RED = "#FF5C75"
YELLOW = "#FFC857"
MUTED = "#A8AEC8"

MAX_ATTEMPTS = 6


# Load dataset
def load_words():
    try:
        with open("words.txt", "r", encoding="utf-8") as file:
            words = [
                word.strip().lower()
                for word in file
                if word.strip().isalpha()
                and len(word.strip()) >= 4
            ]

        if not words:
            raise ValueError("No valid words found in words.txt")

        return words

    except FileNotFoundError:
        messagebox.showerror(
            "Dataset Missing",
            "words.txt was not found.\n"
            "Keep it in the same folder as hangman.py."
        )
        root.destroy()
        return []


# Main application
root = tk.Tk()
root.title("Hangman - Word Challenge")
root.geometry("950x680")
root.minsize(850, 620)
root.configure(bg=BG)

words = load_words()

if not words:
    root.destroy()
    raise SystemExit

# Game variables
secret_word = ""
guessed_letters = set()
wrong_guesses = set()
attempts_left = MAX_ATTEMPTS
game_over = False
letter_buttons = {}


# ==========================================
# HEADER
# ==========================================

header = tk.Frame(root, bg=BG)
header.pack(fill="x", pady=(18, 5))

tk.Label(
    header,
    text="HANGMAN",
    font=("Arial", 30, "bold"),
    fg=WHITE,
    bg=BG
).pack()

tk.Label(
    header,
    text="GUESS THE WORD • SAVE THE HANGMAN!",
    font=("Arial", 10, "bold"),
    fg=ACCENT,
    bg=BG
).pack(pady=4)


# ==========================================
# MAIN CONTENT
# ==========================================

content = tk.Frame(root, bg=BG)
content.pack(fill="both", expand=True, padx=25, pady=15)

# Left panel - Hangman drawing
left_panel = tk.Frame(
    content,
    bg=PANEL,
    width=390,
    height=400
)
left_panel.pack(side="left", fill="both", expand=True, padx=(0, 12))
left_panel.pack_propagate(False)

tk.Label(
    left_panel,
    text="HANGMAN STATUS",
    font=("Arial", 13, "bold"),
    fg=WHITE,
    bg=PANEL
).pack(pady=15)

canvas = tk.Canvas(
    left_panel,
    width=330,
    height=270,
    bg=PANEL,
    highlightthickness=0
)
canvas.pack(pady=5)


# Draw the hangman
def draw_hangman():
    canvas.delete("all")

    # Gallows
    canvas.create_line(
        55, 235, 190, 235,
        fill=WHITE, width=5
    )
    canvas.create_line(
        90, 235, 90, 25,
        fill=WHITE, width=5
    )
    canvas.create_line(
        90, 25, 220, 25,
        fill=WHITE, width=5
    )
    canvas.create_line(
        220, 25, 220, 55,
        fill=WHITE, width=5
    )

    stage = MAX_ATTEMPTS - attempts_left

    if stage >= 1:
        canvas.create_oval(
            195, 55, 245, 105,
            outline=RED, width=4
        )

    if stage >= 2:
        canvas.create_line(
            220, 105, 220, 175,
            fill=RED, width=4
        )

    if stage >= 3:
        canvas.create_line(
            220, 120, 185, 150,
            fill=RED, width=4
        )

    if stage >= 4:
        canvas.create_line(
            220, 120, 255, 150,
            fill=RED, width=4
        )

    if stage >= 5:
        canvas.create_line(
            220, 175, 185, 215,
            fill=RED, width=4
        )

    if stage >= 6:
        canvas.create_line(
            220, 175, 255, 215,
            fill=RED, width=4
        )


# Right panel - Game information
right_panel = tk.Frame(content, bg=PANEL)
right_panel.pack(side="right", fill="both", expand=True, padx=(12, 0))

tk.Label(
    right_panel,
    text="GUESS THE WORD",
    font=("Arial", 15, "bold"),
    fg=WHITE,
    bg=PANEL
).pack(pady=(18, 5))

tk.Label(
    right_panel,
    text="Choose a letter to reveal the hidden word.",
    font=("Arial", 9),
    fg=MUTED,
    bg=PANEL
).pack()


# Hidden word display
word_frame = tk.Frame(right_panel, bg=PANEL)
word_frame.pack(pady=20)

word_label = tk.Label(
    word_frame,
    text="",
    font=("Arial", 25, "bold"),
    fg=YELLOW,
    bg=PANEL
)
word_label.pack()


# Attempts information
attempt_label = tk.Label(
    right_panel,
    text="❤️  6 Attempts Remaining",
    font=("Arial", 13, "bold"),
    fg=GREEN,
    bg=PANEL
)
attempt_label.pack(pady=5)


# Progress bar
progress_bg = tk.Frame(
    right_panel,
    bg="#414563",
    height=12,
    width=280
)
progress_bg.pack(pady=8)
progress_bg.pack_propagate(False)

progress_bar = tk.Frame(
    progress_bg,
    bg=GREEN,
    height=12,
    width=280
)
progress_bar.place(x=0, y=0)


# Feedback message
feedback_label = tk.Label(
    right_panel,
    text="Let's start guessing!",
    font=("Arial", 11, "bold"),
    fg=ACCENT,
    bg=PANEL,
    wraplength=330
)
feedback_label.pack(pady=12)


# ==========================================
# DISPLAY FUNCTIONS
# ==========================================

def update_word():
    display = "  ".join(
        letter.upper() if letter in guessed_letters else "_"
        for letter in secret_word
    )

    word_label.config(text=display)


def update_attempts():
    attempt_label.config(
        text=f"❤️  {attempts_left} Attempts Remaining"
    )

    width = int(280 * attempts_left / MAX_ATTEMPTS)
    progress_bar.config(width=width)

    if attempts_left <= 2:
        progress_bar.config(bg=RED)
        attempt_label.config(fg=RED)
    elif attempts_left <= 4:
        progress_bar.config(bg=YELLOW)
        attempt_label.config(fg=YELLOW)
    else:
        progress_bar.config(bg=GREEN)
        attempt_label.config(fg=GREEN)


def update_alphabet_button(letter):
    letter_buttons[letter].config(
        state="disabled",
        bg="#414563",
        fg="#9299B5",
        relief="flat"
    )


# ==========================================
# RESULT SCREEN
# ==========================================

def show_result(won):
    global game_over

    game_over = True

    # Disable all alphabet buttons
    for button in letter_buttons.values():
        button.config(state="disabled")

    result_window = tk.Toplevel(root)
    result_window.title("Game Result")
    result_window.geometry("430x330")
    result_window.configure(bg=BG)
    result_window.resizable(False, False)
    result_window.transient(root)
    result_window.grab_set()

    if won:
        title = "YOU WIN!"
        emoji = "🏆"
        color = GREEN
        message = "Amazing! You guessed the word!"
    else:
        title = "GAME OVER!"
        emoji = "💔"
        color = RED
        message = "Don't give up! Try again."

    tk.Label(
        result_window,
        text=emoji,
        font=("Arial", 48),
        bg=BG
    ).pack(pady=(20, 5))

    tk.Label(
        result_window,
        text=title,
        font=("Arial", 26, "bold"),
        fg=color,
        bg=BG
    ).pack(pady=5)

    tk.Label(
        result_window,
        text=message,
        font=("Arial", 12),
        fg=WHITE,
        bg=BG
    ).pack(pady=5)

    tk.Label(
        result_window,
        text=f"The correct word was: {secret_word.upper()}",
        font=("Arial", 14, "bold"),
        fg=YELLOW,
        bg=BG
    ).pack(pady=12)

    tk.Button(
        result_window,
        text="PLAY AGAIN",
        font=("Arial", 12, "bold"),
        bg=ACCENT,
        fg=WHITE,
        activebackground="#7161E8",
        activeforeground=WHITE,
        relief="flat",
        cursor="hand2",
        padx=25,
        pady=10,
        command=lambda: [
            result_window.destroy(),
            new_game()
        ]
    ).pack(pady=8)

    tk.Button(
        result_window,
        text="EXIT GAME",
        font=("Arial", 10, "bold"),
        bg="#414563",
        fg=WHITE,
        activebackground="#414563",
        relief="flat",
        cursor="hand2",
        padx=20,
        pady=7,
        command=root.destroy
    ).pack(pady=3)


# ==========================================
# CHECK PLAYER GUESS
# ==========================================

def check_guess(letter):
    global attempts_left

    if game_over or letter in guessed_letters:
        return

    guessed_letters.add(letter)
    update_alphabet_button(letter)

    if letter in secret_word:
        feedback_label.config(
            text="🎉 Excellent! Correct guess!",
            fg=GREEN
        )

        update_word()

        if all(
            character in guessed_letters
            for character in secret_word
        ):
            draw_hangman()
            show_result(True)
            return

    else:
        wrong_guesses.add(letter)
        attempts_left -= 1

        feedback_label.config(
            text=random.choice([
                "Oops! Try another letter.",
                "Not quite! Keep trying.",
                "Don't give up!",
                "Stay focused! You can do it."
            ]),
            fg=RED
        )

        if attempts_left == 2:
            feedback_label.config(
                text="⚠️ Be careful! Only 2 attempts left!",
                fg=YELLOW
            )

        elif attempts_left == 1:
            feedback_label.config(
                text="🔥 Last chance! You can do this!",
                fg=RED
            )

        draw_hangman()
        update_attempts()

        if attempts_left == 0:
            show_result(False)
            return

    update_attempts()


# ==========================================
# ALPHABET BUTTONS
# ==========================================

alphabet_frame = tk.Frame(right_panel, bg=PANEL)
alphabet_frame.pack(pady=10)

for index, letter in enumerate("ABCDEFGHIJKLMNOPQRSTUVWXYZ"):

    row = index // 7
    column = index % 7

    button = tk.Button(
        alphabet_frame,
        text=letter,
        width=3,
        height=1,
        font=("Arial", 10, "bold"),
        bg=ACCENT,
        fg=WHITE,
        activebackground="#7161E8",
        activeforeground=WHITE,
        relief="flat",
        cursor="hand2",
        command=lambda char=letter.lower(): check_guess(char)
    )

    button.grid(
        row=row,
        column=column,
        padx=3,
        pady=4
    )

    letter_buttons[letter.lower()] = button


# ==========================================
# RESTART BUTTON
# ==========================================

def new_game():
    global secret_word
    global guessed_letters
    global wrong_guesses
    global attempts_left
    global game_over

    secret_word = random.choice(words)
    guessed_letters = set()
    wrong_guesses = set()
    attempts_left = MAX_ATTEMPTS
    game_over = False

    update_word()
    draw_hangman()
    update_attempts()

    feedback_label.config(
        text="Let's start guessing!",
        fg=ACCENT
    )

    for button in letter_buttons.values():
        button.config(
            state="normal",
            bg=ACCENT,
            fg=WHITE,
            relief="flat"
        )


# ==========================================
# KEYBOARD SUPPORT
# ==========================================

def keyboard_guess(event):
    letter = event.char.lower()

    if len(letter) == 1 and letter.isalpha():
        if letter in letter_buttons:
            check_guess(letter)


root.bind("<Key>", keyboard_guess)


# ==========================================
# START GAME
# ==========================================

new_game()

root.mainloop()
