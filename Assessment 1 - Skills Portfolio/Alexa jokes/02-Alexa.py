# Alexa Jokes - Python / Tkinter
# Shows a random joke setup, then reveals the punchline when asked.

import json
import random
import tkinter as tk
from pathlib import Path

W, H = 420, 340
# Each palette: background colour first, then colours for the shapes
PALETTES = [["#ff3cac", "#784ba0", "#2b86c5"], ["#f9d423", "#ff4e50", "#8a2be2"],
            ["#00c9a7", "#00d9f5", "#ff0080"], ["#fc466b", "#3f5efb", "#fdbb2d"]]


class AlexaJokes:
    def __init__(self, root):
        self.root = root
        root.title("Alexa Jokes")
        root.resizable(False, False)
        self.current = None  # the joke on screen (setup, punchline)

        # Load the jokes file that sits next to this script
        self.jokes = self.load_jokes(Path(__file__).parent / "resources" / "randomJokes.json")

        # One canvas holds the background, the text and the buttons
        self.canvas = tk.Canvas(root, width=W, height=H, highlightthickness=0)
        self.canvas.pack()
        self.draw_background()

        # White panel so the text is easy to read, then the two text lines
        self.canvas.create_rectangle(20, 25, W - 20, 170, fill="white", outline="black", width=3)
        self.setup = self.canvas.create_text(W / 2, 70, width=360, font=("Arial", 13, "bold"),
                                             text="Press 'Alexa tell me a Joke'")
        self.punch = self.canvas.create_text(W / 2, 135, width=360, font=("Arial", 12, "italic"),
                                             fill="#c2185b", text="")

        # Buttons: (label, action, x, y)
        for text, action, x, y in [("Alexa tell me a Joke", self.tell_joke, W / 2, 205),
                                   ("Show Punchline", self.show_punchline, W / 2, 245),
                                   ("Next Joke", self.tell_joke, W / 2 - 60, 290),
                                   ("Quit", root.destroy, W / 2 + 60, 290)]:
            self.canvas.create_window(x, y, window=tk.Button(root, text=text, width=20 if y < 280 else 10,
                                                             command=action))

    def load_jokes(self, path):
        # This reads the jokes from a JSON file, returning a list of (setup, punchline) tuples.
        try:
            with open(path, encoding="utf-8") as f:
                return [(item["setup"], item["punchline"]) for item in json.load(f)]
        except (FileNotFoundError, KeyError, json.JSONDecodeError):
            return []

    def draw_background(self):
        # this gives the window a new random background each time, with shapes and stars which is cool and funky
        self.canvas.delete("bg")                       # remove the old background
        colours = random.choice(PALETTES)
        self.canvas.configure(bg=colours[0])
        for _ in range(35):
            x, y, r = random.randint(0, W), random.randint(0, H), random.randint(8, 35)
            shape = random.choice([self.canvas.create_oval, self.canvas.create_rectangle])
            shape(x - r, y - r, x + r, y + r, fill=random.choice(colours[1:]), outline="", tags="bg")
        for _ in range(15):
            self.canvas.create_text(random.randint(0, W), random.randint(0, H), text=random.choice("★♪✦"),
                                    font=("Arial", random.randint(14, 30)), fill="white", tags="bg")
        self.canvas.tag_lower("bg")                    # keep the background behind everything else

    def tell_joke(self):
        # Pick a random joke (never the same one twice in a row) and show only the setup
        if not self.jokes:
            self.canvas.itemconfig(self.setup, text="Could not load jokes. Check resources/randomJokes.json")
            return
        self.current = random.choice([j for j in self.jokes if j != self.current] or self.jokes)
        self.canvas.itemconfig(self.setup, text=self.current[0])
        self.canvas.itemconfig(self.punch, text="")   # hide the old punchline
        self.draw_background()                         # new look for every joke

    def show_punchline(self):
        # Reveal the punchline, or prompt the user if no joke has been told yet
        if self.current:
            self.canvas.itemconfig(self.punch, text=self.current[1])
        else:
            self.canvas.itemconfig(self.setup, text="Ask for a joke first!")

#start the program
if __name__ == "__main__":
    root = tk.Tk()
    AlexaJokes(root)
    root.mainloop()