import tkinter as tk
import random

WIDTH, HEIGHT = 300, 500
LANE_COUNT = 3
LANE_WIDTH = WIDTH // LANE_COUNT
CAR_WIDTH, CAR_HEIGHT = 40, 60
PLAYER_Y = 420
TICK_MS = 30
BASE_SPEED, MAX_SPEED = 6, 12
MOVE_SPEED = 5          # px the player slides per tick while a key is held
MIN_GAP = 150           # px of obstacle travel between two spawns
FAIRNESS_BAND = 150     # a car whose top edge is above this line is "near the top"


class CarGame:
    def __init__(self, root):
        self.root = root
        self.root.title("Car Dodge - Ch42: Free Movement")
        self.canvas = tk.Canvas(root, width=WIDTH, height=HEIGHT, bg="#333333")
        self.canvas.pack()
        for lane in range(1, LANE_COUNT):
            self.canvas.create_line(lane * LANE_WIDTH, 0, lane * LANE_WIDTH, HEIGHT,
                                    fill="white", dash=(10, 10))
        self.player_x = (WIDTH - CAR_WIDTH) / 2   # free float px, start centred
        self.keys = set()                          # held keys, e.g. {"Left"} or {"Right"}
        self.score = 0
        self.game_over = False
        self.speed = BASE_SPEED
        self.obstacles = []                        # list of {"item": canvas_id, "lane": int}
        self.distance_since_spawn = MIN_GAP        # let the very first car spawn right away
        self.player = self.canvas.create_rectangle(
            self.player_x, PLAYER_Y, self.player_x + CAR_WIDTH, PLAYER_Y + CAR_HEIGHT,
            fill="cyan")
        self.score_text = self.canvas.create_text(50, 20, text="Score: 0",
                                                  fill="white", font=("Arial", 12))
        # key STATE: press adds to self.keys, release removes from it
        self.root.bind("<KeyPress-Left>", self.on_key_press)
        self.root.bind("<KeyRelease-Left>", self.on_key_release)
        self.root.bind("<KeyPress-Right>", self.on_key_press)
        self.root.bind("<KeyRelease-Right>", self.on_key_release)
        self.root.bind("<space>", self.restart)
        self.game_loop()

    def lane_x(self, lane):
        """Left edge x of a fair column for lane 0/1/2 (obstacles still use columns)."""
        return lane * LANE_WIDTH + (LANE_WIDTH - CAR_WIDTH) // 2

    def on_key_press(self, event):
        """A key went DOWN -> remember it is held (event.keysym is 'Left'/'Right')."""
        self.keys.add(event.keysym)

    def on_key_release(self, event):
        """A key came UP -> stop holding it. discard() is safe even if not present."""
        self.keys.discard(event.keysym)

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
        """Release ONE new obstacle into a FAIR lane (unchanged from Ch16):
        only spawn when, after this one, at least one lane still stays open."""
        occupied = self.occupied_top_lanes()
        free = [lane for lane in range(LANE_COUNT) if lane not in occupied]
        if len(free) <= 1:
            return
        lane = random.choice(free)
        x1 = self.lane_x(lane)
        item = self.canvas.create_rectangle(x1, -CAR_HEIGHT, x1 + CAR_WIDTH, 0, fill="red")
        self.obstacles.append({"item": item, "lane": lane})

    def restart(self, event):
        """Given: clear the list and reset state, including player_x and keys."""
        if not self.game_over:
            return
        for obs in self.obstacles:
            self.canvas.delete(obs["item"])
        self.obstacles = []
        self.score = 0
        self.speed = BASE_SPEED
        self.player_x = (WIDTH - CAR_WIDTH) / 2
        self.keys = set()
        self.game_over = False
        self.distance_since_spawn = MIN_GAP
        self.update_player_position()
        self.canvas.delete("gameover")
        self.canvas.itemconfig(self.score_text, text="Score: 0")
        self.game_loop()

    def update_player_position(self):
        """Slide the player by key STATE, then clamp to the road."""
        if "Left" in self.keys:
            self.player_x -= MOVE_SPEED
        if "Right" in self.keys:
            self.player_x += MOVE_SPEED
        self.player_x = max(0, min(self.player_x, WIDTH - CAR_WIDTH))
        self.canvas.coords(self.player, self.player_x, PLAYER_Y,
                           self.player_x + CAR_WIDTH, PLAYER_Y + CAR_HEIGHT)

    def hit_aabb(self, x1, y1, x2, y2):
        """Return True if the player rectangle overlaps the obstacle rectangle."""
        return (self.player_x < x2 and self.player_x + CAR_WIDTH > x1
                and PLAYER_Y < y2 and PLAYER_Y + CAR_HEIGHT > y1)

    def game_loop(self):
        """One heartbeat: move, fair-spawn, AABB-collide, score & ramp."""
        if self.game_over:
            return
        self.update_player_position()
        self.distance_since_spawn += self.speed
        if self.distance_since_spawn >= MIN_GAP:
            self.spawn_obstacle()
            self.distance_since_spawn = 0
        for obs in list(self.obstacles):
            self.canvas.move(obs["item"], 0, self.speed)
            x1, y1, x2, y2 = self.canvas.coords(obs["item"])
            if self.hit_aabb(x1, y1, x2, y2):
                self.game_over = True
                self.show_game_over()
                return
            if y1 > HEIGHT:
                self.canvas.delete(obs["item"])
                self.obstacles.remove(obs)
                self.score += 1
                self.canvas.itemconfig(self.score_text, text=f"Score: {self.score}")
                self.speed = min(BASE_SPEED + self.score // 5, MAX_SPEED)
        self.root.after(TICK_MS, self.game_loop)


if __name__ == "__main__":
    root = tk.Tk()
    CarGame(root)
    root.mainloop()