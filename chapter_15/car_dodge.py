import tkinter as tk
import random

WIDTH, HEIGHT = 300, 500
LANE_WIDTH = WIDTH // 3
CAR_WIDTH, CAR_HEIGHT = 40, 60
PLAYER_Y = 420
TICK_MS, FALL_SPEED = 30, 6


class CarGame:
    def __init__(self, root):
        self.root = root
        self.root.title("Car Dodge - Ch15 Engine")
        self.canvas = tk.Canvas(root, width=WIDTH, height=HEIGHT, bg="#333333")
        self.canvas.pack()
        for lane in (1, 2):
            self.canvas.create_line(lane * LANE_WIDTH, 0, lane * LANE_WIDTH, HEIGHT,
                                    fill="white", dash=(10, 10))
        self.player_lane = 1
        self.score = 0
        self.game_over = False
        self.player = self.canvas.create_rectangle(0, PLAYER_Y, CAR_WIDTH,
                                                   PLAYER_Y + CAR_HEIGHT, fill="cyan")
        self.obstacle = self.canvas.create_rectangle(0, 0, CAR_WIDTH, CAR_HEIGHT, fill="red")
        self.score_text = self.canvas.create_text(10, 10, anchor="w", fill="white", text="Score: 0")
        self.update_player_position()
        self.respawn_obstacle()
        self.root.bind("<Left>", self.move_left)
        self.root.bind("<Right>", self.move_right)
        self.root.bind("<space>", self.restart)
        self.game_loop()

    def lane_x(self, lane):
        return lane * LANE_WIDTH + (LANE_WIDTH - CAR_WIDTH) // 2

    def update_player_position(self):
        x1 = self.lane_x(self.player_lane)
        self.canvas.coords(self.player, x1, PLAYER_Y, x1 + CAR_WIDTH, PLAYER_Y + CAR_HEIGHT)

    def respawn_obstacle(self):
        self.obstacle_lane = random.randint(0, 2)
        x1 = self.lane_x(self.obstacle_lane)
        self.canvas.coords(self.obstacle, x1, -CAR_HEIGHT, x1 + CAR_WIDTH, 0)

    def move_left(self, event):
        if self.game_over:
            return
        if self.player_lane > 0:
            self.player_lane -= 1
            self.update_player_position()

    def move_right(self, event):
        if self.game_over:
            return
        if self.player_lane < 2:
            self.player_lane += 1
            self.update_player_position()

    def show_game_over(self):
        self.canvas.create_text(WIDTH // 2, HEIGHT // 2 - 15, text="GAME OVER",
                                fill="red", font=("Arial", 28, "bold"), tags="gameover")
        self.canvas.create_text(WIDTH // 2, HEIGHT // 2 + 25,
                                text="Press SPACE to restart",
                                fill="white", font=("Arial", 12), tags="gameover")

    def game_loop(self):
        if self.game_over:
            return
        self.canvas.move(self.obstacle, 0, FALL_SPEED)
        x1, y1, x2, y2 = self.canvas.coords(self.obstacle)
        if (y2 >= PLAYER_Y and y1 <= PLAYER_Y + CAR_HEIGHT
                and self.obstacle_lane == self.player_lane):
            self.game_over = True
            self.show_game_over()
            return
        if y1 > HEIGHT:
            self.score += 1
            self.canvas.itemconfig(self.score_text, text=f"Score: {self.score}")
            self.respawn_obstacle()
        self.root.after(TICK_MS, self.game_loop)

    def restart(self, event):
        if not self.game_over:
            return
        self.score = 0
        self.player_lane = 1
        self.game_over = False
        self.update_player_position()
        self.respawn_obstacle()
        self.canvas.delete("gameover")
        self.canvas.itemconfig(self.score_text, text="Score: 0")
        self.game_loop()


if __name__ == "__main__":
    root = tk.Tk()
    CarGame(root)
    root.mainloop()