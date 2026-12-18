import tkinter as tk
import random

WIDTH, HEIGHT = 300, 500
LANE_COUNT = 3
LANE_WIDTH = WIDTH // LANE_COUNT
CAR_WIDTH, CAR_HEIGHT = 40, 60
PLAYER_Y = 420
TICK_MS = 30
BASE_SPEED, MAX_SPEED = 6, 12
MIN_GAP = 150          # px of travel between two spawns
FAIRNESS_BAND = 150    # a car whose top edge is above this line is "near the top"


class CarGame:
    def __init__(self, root):
        self.root = root
        self.root.title("Car Dodge - Ch16: Many Obstacles")
        self.canvas = tk.Canvas(root, width=WIDTH, height=HEIGHT, bg="#333333")
        self.canvas.pack()
        for lane in range(1, LANE_COUNT):
            self.canvas.create_line(lane * LANE_WIDTH, 0, lane * LANE_WIDTH, HEIGHT,
                                    fill="white", dash=(10, 10))
        self.player_lane = 1
        self.score = 0
        self.game_over = False
        self.speed = BASE_SPEED
        self.obstacles = []                  # list of {"item": canvas_id, "lane": int}
        self.distance_since_spawn = MIN_GAP  # let the very first car spawn right away
        self.player = self.canvas.create_rectangle(0, PLAYER_Y, CAR_WIDTH,
                                                   PLAYER_Y + CAR_HEIGHT, fill="cyan")
        self.score_text = self.canvas.create_text(10, 10, anchor="w", fill="white",
                                                  text="Score: 0")
        self.update_player_position()
        self.root.bind("<Left>", self.move_left)
        self.root.bind("<Right>", self.move_right)
        self.root.bind("<space>", self.restart)
        self.game_loop()

    def lane_x(self, lane):
        return lane * LANE_WIDTH + (LANE_WIDTH - CAR_WIDTH) // 2

    def update_player_position(self):
        x1 = self.lane_x(self.player_lane)
        self.canvas.coords(self.player, x1, PLAYER_Y, x1 + CAR_WIDTH, PLAYER_Y + CAR_HEIGHT)

    def move_left(self, event):
        if self.game_over:
            return
        if self.player_lane > 0:
            self.player_lane -= 1
            self.update_player_position()

    def move_right(self, event):
        if self.game_over:
            return
        if self.player_lane < LANE_COUNT - 1:
            self.player_lane += 1
            self.update_player_position()

    def show_game_over(self):
        self.canvas.create_text(WIDTH // 2, HEIGHT // 2 - 15, text="GAME OVER",
                                fill="red", font=("Arial", 28, "bold"), tags="gameover")
        self.canvas.create_text(WIDTH // 2, HEIGHT // 2 + 25,
                                text="Press SPACE to restart",
                                fill="white", font=("Arial", 12), tags="gameover")

    def occupied_top_lanes(self):
        """Lanes that already have a car whose top edge is inside the fairness band."""
        occupied = set()
        for obs in self.obstacles:
            x1, y1, x2, y2 = self.canvas.coords(obs["item"])
            if y1 < FAIRNESS_BAND:
                occupied.add(obs["lane"])
        return occupied

    def spawn_obstacle(self):
        occupied = self.occupied_top_lanes()
        free = [lane for lane in range(LANE_COUNT) if lane not in occupied]
        if len(free) <= 1:                 # never fill the last open lane
            return
        lane = random.choice(free)
        x1 = self.lane_x(lane)
        item = self.canvas.create_rectangle(x1, -CAR_HEIGHT, x1 + CAR_WIDTH, 0, fill="red")
        self.obstacles.append({"item": item, "lane": lane})

    def game_loop(self):
        if self.game_over:
            return
        self.distance_since_spawn += self.speed
        if self.distance_since_spawn >= MIN_GAP:
            self.spawn_obstacle()
            self.distance_since_spawn = 0
        for obs in list(self.obstacles):   # iterate a COPY: we remove inside the loop
            self.canvas.move(obs["item"], 0, self.speed)
            x1, y1, x2, y2 = self.canvas.coords(obs["item"])
            if (y2 >= PLAYER_Y and y1 <= PLAYER_Y + CAR_HEIGHT
                    and obs["lane"] == self.player_lane):
                self.game_over = True
                self.show_game_over()
                return
            if y1 > HEIGHT:                # fully off-screen -> a point
                self.canvas.delete(obs["item"])
                self.obstacles.remove(obs)
                self.score += 1
                self.canvas.itemconfig(self.score_text, text=f"Score: {self.score}")
                self.speed = min(BASE_SPEED + self.score // 5, MAX_SPEED)
        self.root.after(TICK_MS, self.game_loop)

    def restart(self, event):
        if not self.game_over:
            return
        for obs in self.obstacles:
            self.canvas.delete(obs["item"])
        self.obstacles = []
        self.score = 0
        self.speed = BASE_SPEED
        self.player_lane = 1
        self.game_over = False
        self.distance_since_spawn = MIN_GAP
        self.update_player_position()
        self.canvas.delete("gameover")
        self.canvas.itemconfig(self.score_text, text="Score: 0")
        self.game_loop()


if __name__ == "__main__":
    root = tk.Tk()
    CarGame(root)
    root.mainloop()