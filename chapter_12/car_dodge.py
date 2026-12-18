import tkinter as tk

root = tk.Tk()
canvas = tk.Canvas(root, width=300, height=500, bg="#333333")
canvas.pack()

canvas.create_line(100, 0, 100, 500, dash=(10, 10), fill="white")
canvas.create_line(200, 0, 200, 500, dash=(10, 10), fill="white")

player_x = 150
player = canvas.create_rectangle(player_x - 20, 420, player_x + 20, 480, fill="cyan")

obstacle_y = 0
obstacle = canvas.create_rectangle(130, obstacle_y, 170, obstacle_y + 60, fill="red")

score = 0
score_text = canvas.create_text(10, 10, anchor="w", fill="white", text="Score: 0")

def move_left(event):                       # (3) 補回 event 參數
    global player_x
    player_x = player_x - 30
    canvas.coords(player, player_x - 20, 420, player_x + 20, 480)

def move_right(event):
    global player_x
    player_x = player_x + 30
    canvas.coords(player, player_x - 20, 420, player_x + 20, 480)

def tick():                                 # (1) 補回行尾的冒號 :
    global obstacle_y, score                # (2) 補回 global，讓 tick 能改全域變數
    obstacle_y = obstacle_y + 5
    canvas.coords(obstacle, 130, obstacle_y, 170, obstacle_y + 60)
    if obstacle_y + 60 >= 420 and abs(150 - player_x) < 40:
        canvas.create_text(150, 250, fill="red", text="CRASH!")
        return
    if obstacle_y > 500:
        obstacle_y = 0
        score = score + 1
        canvas.itemconfig(score_text, text="Score: " + str(score))
    root.after(30, tick)

root.bind("<Left>", move_left)
root.bind("<Right>", move_right)
root.after(30, tick)
root.mainloop()