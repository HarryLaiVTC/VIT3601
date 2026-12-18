import sqlite3
import tkinter as tk

conn = sqlite3.connect("scores.db")
conn.execute("CREATE TABLE IF NOT EXISTS scores (id INTEGER PRIMARY KEY, name TEXT, score INTEGER)")
rows = conn.execute("SELECT name, score FROM scores ORDER BY score DESC").fetchall()
conn.close()

root = tk.Tk()
canvas = tk.Canvas(root, width=500, height=500, bg="#333333")
canvas.pack()
canvas.create_text(250, 60, text="Leaderboard", fill="white", font=("Arial", 28))
y = 130
for name, score in rows[:5]:
    canvas.create_text(250, y, text=name + ": " + str(score), fill="yellow", font=("Arial", 20))
    y += 40
root.mainloop()