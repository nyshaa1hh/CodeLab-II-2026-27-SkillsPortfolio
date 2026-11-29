# Arithmetic Quiz - Python / Tkinter

import random
import tkinter as tk

#Settings
RANGES = {"easy": (1, 9), "moderate": (10, 99), "advanced": (1000, 9999)}  # number range per level
GRADES = [(90, "A+"), (80, "A"), (70, "B"), (60, "C"), (50, "D"), (0, "F")]
COLOURS = {"menu": "#1e1e2e", "easy": "#1f5c3f", "moderate": "#3b3a7a",
           "advanced": "#6b2d2d", "results": "#2a4d69"}  # background for each screen
GREEN, RED = "#2e9e4f", "#b3261e"                        # flash colours for right or wrong
PRAISE = ["Brilliant!", "Nailed it!", "Spot on!", "Nice work!"]
RETRY = ["So close! Have another go.", "Not quite, one more try.", "Almost! try again."]
GRADE_MSG = {"A+": "Flawless, you're a math genius!", "A": "Excellent work!",
             "B": "Great job!", "C": "You're doing amazing!", "D": "you're getting there!", "F": "let's do it one more time!"} 


class ArithmeticQuiz:
    TOTAL = 10        # questions per round
    FLASH_MS = 1100   # how long the coloured feedback stays on screen

    def __init__(self, root):
        self.root = root
        root.title("Arithmetic Quiz")
        root.geometry("460x380")
        root.resizable(False, False)
        # One frame holds the whole screen; we empty and refill it to change screens
        self.frame = tk.Frame(root, padx=24, pady=20)
        self.frame.pack(fill="both", expand=True)
        self.show_menu()

    # Helpers
    def new_screen(self, colour):
        # Clear the old screen and paint the new background colour
        for w in self.frame.winfo_children():
            w.destroy()
        self.set_background(colour)

    def set_background(self, colour):
        # Recolours the window, frame and every label (this makes the background change)
        self.bg = colour
        self.root.configure(bg=colour)
        self.frame.configure(bg=colour)
        for w in self.frame.winfo_children():
            if isinstance(w, tk.Label):
                w.configure(bg=colour)

    def label(self, text, size=11, bold=False):
        # Adds a white label to the screen
        lab = tk.Label(self.frame, text=text, bg=self.bg, fg="white",
                       font=("Helvetica", size, "bold" if bold else "normal"))
        lab.pack(pady=4)
        return lab

    def button(self, text, command):
        # Adds a button to the screen
        tk.Button(self.frame, text=text, font=("Helvetica", 11), width=24,
                  pady=4, command=command).pack(pady=4)

    # Screens 
    def show_menu(self):
        # Reset the round, then show one button per difficulty
        self.new_screen(COLOURS["menu"])
        self.question_num, self.score, self.streak = 0, 0, 0
        self.label("DIFFICULTY LEVEL", 18, True)
        self.label("Choose a difficulty (10 questions):")
        for name in RANGES:
            # "lvl=name" saves the current value so each button keeps its own level
            self.button(name.capitalize(), lambda lvl=name: self.start(lvl))

    def start(self, level):
        self.level = level
        self.next_question()

    def next_question(self):
        # Make a new random question, or finish after question 10
        if self.question_num == self.TOTAL:
            self.show_results()
            return
        self.question_num += 1
        self.attempt = 1
        low, high = RANGES[self.level]
        self.a, self.b = random.randint(low, high), random.randint(low, high)
        self.op = random.choice(["+", "-"])
        self.answer = self.a + self.b if self.op == "+" else self.a - self.b
        self.show_question()

    def show_question(self):
        # Draw the question screen: progress, the sum, input box and Submit button
        self.new_screen(COLOURS[self.level])
        self.locked = False  # Submit works again for this question
        info = f"Question {self.question_num}/{self.TOTAL}   Score: {self.score}"
        if self.streak >= 3:
            info += f"   Streak: {self.streak}"
        self.label(info, 10, True)
        self.label(f"Attempt {self.attempt} ({'10' if self.attempt == 1 else '5'} pts)", 9)
        self.label(f"{self.a} {self.op} {self.b} =", 22, True)

        # Answer box: cursor starts inside it and Enter submits
        self.entry = tk.Entry(self.frame, font=("Helvetica", 14), justify="center", width=12)
        self.entry.pack(pady=8)
        self.entry.focus_set()
        self.entry.bind("<Return>", lambda e: self.check_answer())
        self.button("Submit", self.check_answer)
        self.message = self.label("", 12, True)  # feedback text appears here

    def flash(self, text, colour):
        # Show a message and turn the background green or red
        self.set_background(colour)
        self.message.config(text=text)

    def check_answer(self):
        # MAIN LOGIC: marks the player's answer

        # 1. Ignore clicks while feedback is showing (stops double submitting)
        if self.locked:
            return

        # 2. Only accept whole numbers
        try:
            guess = int(self.entry.get().strip())
        except ValueError:
            self.message.config(text="Enter a whole number before submitting.")
            self.entry.delete(0, tk.END)
            return

        self.locked = True  # 3. Lock until the feedback is finished

        # 4. Compare with the correct answer
        if guess == self.answer:
            points = 10 if self.attempt == 1 else 5   # fewer points on 2nd attempt
            self.score += points
            self.streak += 1
            self.flash(f"{random.choice(PRAISE)} +{points} points", GREEN)
            self.root.after(self.FLASH_MS, self.next_question)
        elif self.attempt == 1:
            self.attempt = 2                           # one more try
            self.streak = 0
            self.flash(random.choice(RETRY), RED)
            self.root.after(self.FLASH_MS, self.show_question)
        else:
            self.streak = 0                            # out of attempts: show answer, move on
            self.flash(f"Out of attempts. The answer was {self.answer}.", RED)
            self.root.after(self.FLASH_MS + 500, self.next_question)

    def show_results(self):
        # Final screen: score, grade and replay / exit buttons
        self.new_screen(COLOURS["results"])
        grade = next(g for limit, g in GRADES if self.score >= limit)  # first limit reached
        self.label("FINAL RESULTS", 18, True)
        self.label(f"Score: {self.score} / {self.TOTAL * 10}", 14, True)
        self.label(f"Rank: {grade}", 13)
        self.label(GRADE_MSG[grade])
        self.button("Play Again", self.show_menu)
        self.button("Exit", self.root.destroy)


#Start the program
if __name__ == "__main__":
    root = tk.Tk()
    ArithmeticQuiz(root)
    root.mainloop()