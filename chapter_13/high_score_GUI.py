import tkinter as tk

def load_high_score(filename):
    try:
        f = open(filename, "r")
        text = f.read()
        f.close()
        return int(text)
    except (FileNotFoundError, ValueError):
        return 0

high = load_high_score("highscore.txt")

root = tk.Tk()
canvas = tk.Canvas(root, width=500, height=500, bg="#333333")
canvas.pack()
canvas.create_text(250, 180, text="High score", fill="white", font=("Arial", 28))
canvas.create_text(250, 300, text=str(high), fill="yellow", font=("Arial", 60))
root.mainloop()