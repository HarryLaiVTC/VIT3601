import tkinter as tk
from leaderboard import add_score, top_scores   # 用今天的共用排行榜模組

root = tk.Tk()
canvas = tk.Canvas(root, width=300, height=240, bg="#333333")
canvas.pack()
board = canvas.create_text(150, 20, anchor="n", fill="white", font=("Arial", 20))

def refresh():
    rows = top_scores(3)                         # 已排好的 (name, score) 前三名
    lines = "\n".join(f"{name}  {score}" for name, score in rows) or "(no scores yet)"
    canvas.itemconfig(board, text="Leaderboard\n" + lines)

def save():
    add_score(entry.get(), 120)                  # 示範：固定 100 分
    refresh()

entry = tk.Entry(root)
entry.pack()
tk.Button(root, text="Save", command=save).pack()

refresh()
root.mainloop()