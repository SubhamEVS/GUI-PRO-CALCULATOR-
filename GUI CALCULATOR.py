import customtkinter as ctk
import math
import numpy as np
import matplotlib.pyplot as plt
import sqlite3
import speech_recognition as sr
import pyttsx3
from tkinter import messagebox

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

class Calculator:
    def __init__(self, root):
        self.root = root
        self.root.title("PRO Calculator")
        self.root.geometry("420x650")

        self.expression = ""
        self.mode = "DEG"

        self.engine = pyttsx3.init()

        self.db = sqlite3.connect("calc.db")
        self.cur = self.db.cursor()
        self.cur.execute("CREATE TABLE IF NOT EXISTS history(exp TEXT, res TEXT)")

        self.entry = ctk.CTkEntry(root, font=("Arial", 28), height=60, justify="right")
        self.entry.pack(fill="x", padx=10, pady=10)

        self.frame = ctk.CTkFrame(root)
        self.frame.pack(expand=True, fill="both")

        self.create_buttons()

    def create_buttons(self):
        buttons = [
            ("7", self.add), ("8", self.add), ("9", self.add), ("/", self.add),
            ("4", self.add), ("5", self.add), ("6", self.add), ("*", self.add),
            ("1", self.add), ("2", self.add), ("3", self.add), ("-", self.add),
            ("0", self.add), (".", self.add), ("=", self.calculate), ("+", self.add),

            ("(", self.add), (")", self.add), ("C", self.clear), ("⌫", self.backspace),(",", self.add),

            ("sin", self.func), ("cos", self.func), ("tan", self.func), ("log", self.func),
            ("sqrt", self.func), ("^", self.power), ("π", self.pi), ("e", self.e),("x", self.add),

            ("DEG/RAD", self.toggle_mode), ("Graph", self.plot), ("Voice", self.voice_input), ("Theme", self.theme)
        ]

        rows = 0
        cols = 4

        for i, (text, cmd) in enumerate(buttons):
            r = i // cols
            c = i % cols

            btn = ctk.CTkButton(self.frame, text=text, font=("Arial", 16),
                                command=lambda t=text, c=cmd: self.animate(t, c))
            btn.grid(row=r, column=c, padx=5, pady=5, sticky="nsew")

        for i in range(10):
            self.frame.grid_rowconfigure(i, weight=1)
        for i in range(4):
            self.frame.grid_columnconfigure(i, weight=1)

    def animate(self, text, cmd):
        self.entry.configure(border_color="cyan")
        self.root.after(100, lambda: self.entry.configure(border_color="gray"))
        cmd(text)

    def add(self, val):
        self.expression += str(val)
        self.update()

    def func(self, name):
        self.expression += name + "("
        self.update()

    def power(self, _=None):
        self.expression += "**"
        self.update()

    def pi(self, _=None):
        self.expression += "math.pi"
        self.update()

    def e(self, _=None):
        self.expression += "math.e"
        self.update()

    def clear(self, _=None):
        self.expression = ""
        self.update()

    def backspace(self, _=None):
        self.expression = self.expression[:-1]
        self.update()

    def toggle_mode(self, _=None):
        self.mode = "RAD" if self.mode == "DEG" else "DEG"
        self.entry.delete(0, "end")
        self.entry.insert(0, self.mode)

    def update(self):
        self.entry.delete(0, "end")
        self.entry.insert(0, self.expression)

    def sin(self, x):
        return math.sin(math.radians(x)) if self.mode == "DEG" else math.sin(x)

    def cos(self, x):
        return math.cos(math.radians(x)) if self.mode == "DEG" else math.cos(x)

    def tan(self, x):
        return math.tan(math.radians(x)) if self.mode == "DEG" else math.tan(x)

    def calculate(self, _=None):
        try:
            allowed = {
                "sin": self.sin,
                "cos": self.cos,
                "tan": self.tan,
                "log": math.log10,
                "sqrt": math.sqrt,
                "math": math
            }

            result = str(eval(self.expression, {"__builtins__": None}, allowed))
            self.save(self.expression, result)
            self.speak(result)
            self.expression = result
        except Exception as e:
            self.expression = "Error"
        self.update()

    def plot(self, _=None):
     try:
        exp = self.entry.get().strip()

        # If user enters a point like (2,3)
        if exp.startswith("(") and "," in exp:
            point = eval(exp)
            x_val, y_val = point

            plt.figure()
            plt.scatter(x_val, y_val)
            plt.title(f"Point {point}")
            plt.grid(True)
            plt.show()
            return

        # Otherwise treat as function
        if "x" not in exp:
            messagebox.showwarning("Warning", "Use variable 'x' or enter point like (2,3)")
            return

        x = np.linspace(-10, 10, 1000)

        funcs = {
            "sin": lambda x: np.sin(np.radians(x)) if self.mode=="DEG" else np.sin(x),
            "cos": lambda x: np.cos(np.radians(x)) if self.mode=="DEG" else np.cos(x),
            "tan": lambda x: np.tan(np.radians(x)) if self.mode=="DEG" else np.tan(x),
            "log": np.log10,
            "sqrt": np.sqrt,
            "x": x,
            "np": np
        }

        y = eval(exp, {"__builtins__": None}, funcs)
        y = np.array(y, dtype=float)
        y[np.isinf(y)] = np.nan

        plt.figure()
        plt.plot(x, y)
        plt.title(f"Graph of {exp}")
        plt.grid(True)
        plt.show()

     except Exception as e:
        messagebox.showerror("Graph Error", str(e))

    def voice_input(self, _=None):
        r = sr.Recognizer()
        with sr.Microphone() as source:
            try:
                self.entry.delete(0, "end")
                self.entry.insert(0, "Listening...")
                audio = r.listen(source, timeout=5)
                text = r.recognize_google(audio)
                text = text.replace("plus", "+").replace("minus", "-").replace("into", "*")
                self.expression = text
            except Exception as e:
                self.expression = "Voice Error"
        self.update()

    def speak(self, text):
        self.engine.say(text)
        self.engine.runAndWait()

    def save(self, exp, res):
        self.cur.execute("INSERT INTO history VALUES(?,?)", (exp, res))
        self.db.commit()

    def theme(self, _=None):
        if ctk.get_appearance_mode() == "Dark":
            ctk.set_appearance_mode("light")
        else:
            ctk.set_appearance_mode("dark")


root = ctk.CTk()
app = Calculator(root)
root.mainloop()
