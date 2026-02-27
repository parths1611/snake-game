import json
import random
import tkinter as tk
from pathlib import Path
from tkinter import messagebox


WORD_LENGTH = 5
MAX_ATTEMPTS = 6

COLOR_BG = "#121213"
COLOR_TEXT = "#FFFFFF"
COLOR_EMPTY = "#3A3A3C"
COLOR_MISS = "#3A3A3C"
COLOR_PRESENT = "#B59F3B"
COLOR_HIT = "#538D4E"


class WordleGame:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Wordle (Tkinter)")
        self.root.configure(bg=COLOR_BG)
        self.root.resizable(False, False)

        self.base_dir = Path(__file__).resolve().parent
        self.words_path = self.base_dir / "words.json"
        self.stats_path = self.base_dir / "stats.json"

        self.answers, self.valid_words = self.load_words()
        self.stats = self.load_stats()

        self.board_cells = []
        self.keyboard_cells = {}
        self.attempt = 0
        self.guesses = []
        self.game_over = False
        self.answer = ""

        self.build_ui()
        self.start_new_game()

    def load_words(self):
        if not self.words_path.exists():
            raise FileNotFoundError(f"Missing words file: {self.words_path}")

        with self.words_path.open("r", encoding="utf-8") as file:
            data = json.load(file)

        answers = {word.strip().upper() for word in data.get("answers", [])}
        valid = {word.strip().upper() for word in data.get("valid_words", [])}

        answers = {w for w in answers if len(w) == WORD_LENGTH and w.isalpha()}
        valid = {w for w in valid if len(w) == WORD_LENGTH and w.isalpha()}
        valid.update(answers)

        if not answers:
            raise ValueError("No valid 5-letter answers found in words.json")

        return sorted(answers), valid

    def load_stats(self):
        default_stats = {
            "games_played": 0,
            "wins": 0,
            "losses": 0,
            "current_streak": 0,
            "best_streak": 0,
            "last_answer": "",
            "last_guesses": []
        }

        if not self.stats_path.exists():
            return default_stats

        try:
            with self.stats_path.open("r", encoding="utf-8") as file:
                data = json.load(file)
            default_stats.update(data)
        except (json.JSONDecodeError, OSError):
            return default_stats

        return default_stats

    def save_stats(self):
        payload = dict(self.stats)
        try:
            with self.stats_path.open("w", encoding="utf-8") as file:
                json.dump(payload, file, indent=2)
        except OSError as err:
            messagebox.showerror("Save Error", f"Could not save stats:\n{err}")

    def build_ui(self):
        title = tk.Label(
            self.root,
            text="WORDLE",
            bg=COLOR_BG,
            fg=COLOR_TEXT,
            font=("Helvetica", 24, "bold")
        )
        title.grid(row=0, column=0, columnspan=2, padx=10, pady=(12, 8))

        self.stats_label = tk.Label(
            self.root,
            text="",
            bg=COLOR_BG,
            fg="#CFCFCF",
            font=("Helvetica", 10)
        )
        self.stats_label.grid(row=1, column=0, columnspan=2, pady=(0, 8))

        board_frame = tk.Frame(self.root, bg=COLOR_BG)
        board_frame.grid(row=2, column=0, padx=12, pady=8)
        for r in range(MAX_ATTEMPTS):
            row_cells = []
            for c in range(WORD_LENGTH):
                cell = tk.Label(
                    board_frame,
                    text="",
                    width=4,
                    height=2,
                    font=("Helvetica", 18, "bold"),
                    bg=COLOR_EMPTY,
                    fg=COLOR_TEXT,
                    relief="ridge",
                    bd=2
                )
                cell.grid(row=r, column=c, padx=3, pady=3)
                row_cells.append(cell)
            self.board_cells.append(row_cells)

        control_frame = tk.Frame(self.root, bg=COLOR_BG)
        control_frame.grid(row=3, column=0, padx=12, pady=(8, 4), sticky="w")

        self.entry = tk.Entry(
            control_frame,
            width=12,
            font=("Helvetica", 14),
            justify="center"
        )
        self.entry.grid(row=0, column=0, padx=(0, 8))
        self.entry.bind("<Return>", self.on_submit)

        submit_btn = tk.Button(
            control_frame,
            text="Submit",
            command=self.on_submit,
            width=10
        )
        submit_btn.grid(row=0, column=1, padx=(0, 8))

        new_game_btn = tk.Button(
            control_frame,
            text="New Game",
            command=self.start_new_game,
            width=10
        )
        new_game_btn.grid(row=0, column=2)

        self.status_label = tk.Label(
            self.root,
            text="Enter a 5-letter word",
            bg=COLOR_BG,
            fg="#DDDDDD",
            font=("Helvetica", 11)
        )
        self.status_label.grid(row=4, column=0, columnspan=2, padx=10, pady=(6, 10))

        keyboard_frame = tk.Frame(self.root, bg=COLOR_BG)
        keyboard_frame.grid(row=5, column=0, padx=12, pady=(0, 12), sticky="w")
        keyboard_rows = ["QWERTYUIOP", "ASDFGHJKL", "ZXCVBNM"]
        for row_index, letters in enumerate(keyboard_rows):
            row_frame = tk.Frame(keyboard_frame, bg=COLOR_BG)
            row_frame.grid(row=row_index, column=0, pady=2)
            for letter in letters:
                key = tk.Label(
                    row_frame,
                    text=letter,
                    width=3,
                    height=1,
                    font=("Helvetica", 10, "bold"),
                    bg=COLOR_EMPTY,
                    fg=COLOR_TEXT,
                    relief="flat"
                )
                key.pack(side="left", padx=2)
                self.keyboard_cells[letter] = key

    def update_stats_label(self):
        games = self.stats["games_played"]
        wins = self.stats["wins"]
        win_rate = int((wins / games) * 100) if games else 0
        streak = self.stats["current_streak"]
        best = self.stats["best_streak"]
        self.stats_label.config(
            text=f"Played: {games}   Wins: {wins}   Win Rate: {win_rate}%   Streak: {streak}   Best: {best}"
        )

    def start_new_game(self):
        self.answer = random.choice(self.answers)
        self.attempt = 0
        self.guesses = []
        self.game_over = False

        for row in self.board_cells:
            for cell in row:
                cell.config(text="", bg=COLOR_EMPTY)

        for key in self.keyboard_cells.values():
            key.config(bg=COLOR_EMPTY)

        self.entry.delete(0, tk.END)
        self.entry.focus_set()
        self.status_label.config(text="Enter a 5-letter word")
        self.update_stats_label()

    def on_submit(self, _event=None):
        if self.game_over:
            self.status_label.config(text="Game is over. Click New Game to play again.")
            return

        guess = self.entry.get().strip().upper()
        validation_error = self.validate_guess(guess)
        if validation_error:
            self.status_label.config(text=validation_error)
            return

        self.entry.delete(0, tk.END)
        self.process_guess(guess)

    def validate_guess(self, guess: str):
        if len(guess) != WORD_LENGTH:
            return "Guess must be exactly 5 letters."
        if not guess.isalpha():
            return "Only alphabetic letters are allowed."
        if guess not in self.valid_words:
            return "Word not in dictionary list."
        return None

    def evaluate_guess(self, guess: str):
        result = ["miss"] * WORD_LENGTH
        answer_chars = list(self.answer)

        for i, ch in enumerate(guess):
            if ch == answer_chars[i]:
                result[i] = "hit"
                answer_chars[i] = None

        for i, ch in enumerate(guess):
            if result[i] == "hit":
                continue
            if ch in answer_chars:
                result[i] = "present"
                answer_chars[answer_chars.index(ch)] = None

        return result

    def process_guess(self, guess: str):
        result = self.evaluate_guess(guess)
        row = self.board_cells[self.attempt]
        color_priority = {"miss": 0, "present": 1, "hit": 2}

        for i, ch in enumerate(guess):
            state = result[i]
            bg = COLOR_MISS
            if state == "present":
                bg = COLOR_PRESENT
            elif state == "hit":
                bg = COLOR_HIT

            row[i].config(text=ch, bg=bg)

            key = self.keyboard_cells[ch]
            old_bg = key.cget("bg")
            old_state = "miss"
            if old_bg == COLOR_PRESENT:
                old_state = "present"
            elif old_bg == COLOR_HIT:
                old_state = "hit"
            if color_priority[state] >= color_priority[old_state]:
                key.config(bg=bg)

        self.guesses.append(guess)
        self.attempt += 1

        if guess == self.answer:
            self.finish_game(won=True)
            return

        if self.attempt >= MAX_ATTEMPTS:
            self.finish_game(won=False)
            return

        guesses_left = MAX_ATTEMPTS - self.attempt
        self.status_label.config(text=f"Try again. {guesses_left} guesses left.")

    def finish_game(self, won: bool):
        self.game_over = True
        self.stats["games_played"] += 1
        self.stats["last_answer"] = self.answer
        self.stats["last_guesses"] = self.guesses

        if won:
            self.stats["wins"] += 1
            self.stats["current_streak"] += 1
            self.stats["best_streak"] = max(
                self.stats["best_streak"], self.stats["current_streak"]
            )
            self.status_label.config(
                text=f"You won in {self.attempt} guess(es)! Answer: {self.answer}"
            )
        else:
            self.stats["losses"] += 1
            self.stats["current_streak"] = 0
            self.status_label.config(text=f"Out of guesses. The word was {self.answer}.")

        self.save_stats()
        self.update_stats_label()


def main():
    root = tk.Tk()
    WordleGame(root)
    root.mainloop()


if __name__ == "__main__":
    main()
