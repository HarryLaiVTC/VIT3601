import tkinter as tk
import random

WIDTH, HEIGHT = 380, 500       # widened: 40px scenery strip on each side
ROAD_W = 300                   # the drivable road (the middle)
SIDE = (WIDTH - ROAD_W) // 2   # 40px side strips where the parallax scenery lives
LANE_COUNT = 3
LANE_WIDTH = ROAD_W // LANE_COUNT
CAR_WIDTH, CAR_HEIGHT = 40, 60
PLAYER_Y = 420
TICK_MS = 30
BASE_SPEED, MAX_SPEED = 6, 12
MOVE_SPEED = 5          # px the player slides per tick while a key is held
MIN_GAP = 150           # px of obstacle travel between two spawns
FAIRNESS_BAND = 150     # a car whose top edge is above this line is "near the top"
SCENERY_H = 24          # height of one roadside marker
SCENERY_COUNT = 5       # markers per side strip


class CarGame:
    def __init__(self, root):
        self.root = root
        self.root.title("Car Dodge - Ch43: Parallax Roadside")
        self.canvas = tk.Canvas(root, width=WIDTH, height=HEIGHT, bg="#333333")
        self.canvas.pack()
        # the two side strips (the parallax scenery band), one on each side of the road
        self.canvas.create_rectangle(0, 0, SIDE, HEIGHT, fill="#1b3a1b")
        self.canvas.create_rectangle(WIDTH - SIDE, 0, WIDTH, HEIGHT, fill="#1b3a1b")
        # lane divider lines, now inside the road (offset by SIDE)
        for lane in range(1, LANE_COUNT):
            x = SIDE + lane * LANE_WIDTH
            self.canvas.create_line(x, 0, x, HEIGHT, fill="white", dash=(10, 10))
        self.player_x = SIDE + (ROAD_W - CAR_WIDTH) / 2   # centred on the road
        self.keys = set()
        self.score = 0
        self.game_over = False
        self.speed = BASE_SPEED
        self.obstacles = []
        self.distance_since_spawn = MIN_GAP
        self.player = self.canvas.create_rectangle(
            self.player_x, PLAYER_Y, self.player_x + CAR_WIDTH, PLAYER_Y + CAR_HEIGHT,
            fill="cyan")
        self.score_text = self.canvas.create_text(WIDTH // 2, 20, text="Score: 0",
                                                  fill="white", font=("Arial", 12))
        self.scenery = []
        self.init_scenery()
        self.root.bind("<KeyPress-Left>", self.on_key_press)
        self.root.bind("<KeyRelease-Left>", self.on_key_release)
        self.root.bind("<KeyPress-Right>", self.on_key_press)
        self.root.bind("<KeyRelease-Right>", self.on_key_release)
        self.root.bind("<space>", self.restart)
        self.game_loop()

    def lane_x(self, lane):
        """Left edge x of a fair column inside the road (offset by the side strip)."""
        return SIDE + lane * LANE_WIDTH + (LANE_WIDTH - CAR_WIDTH) // 2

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
        """Release ONE new obstacle into a FAIR lane (unchanged from Ch16)."""
        occupied = self.occupied_top_lanes()
        free = [lane for lane in range(LANE_COUNT) if lane not in occupied]
        if len(free) <= 1:
            return
        lane = random.choice(free)
        x1 = self.lane_x(lane)
        item = self.canvas.create_rectangle(x1, -CAR_HEIGHT, x1 + CAR_WIDTH, 0, fill="red")
        self.obstacles.append({"item": item, "lane": lane})


    def update_player_position(self):
        """Given: slide by key STATE, then clamp to the ROAD (not the whole window)."""
        if "Left" in self.keys:
            self.player_x -= MOVE_SPEED
        if "Right" in self.keys:
            self.player_x += MOVE_SPEED
        self.player_x = max(SIDE, min(self.player_x, SIDE + ROAD_W - CAR_WIDTH))
        self.canvas.coords(self.player, self.player_x, PLAYER_Y,
                           self.player_x + CAR_WIDTH, PLAYER_Y + CAR_HEIGHT)

    def hit_aabb(self, x1, y1, x2, y2):
        """Given: True if the player rectangle overlaps the obstacle rectangle."""
        return (self.player_x < x2 and self.player_x + CAR_WIDTH > x1
                and PLAYER_Y < y2 and PLAYER_Y + CAR_HEIGHT > y1)

    def restart(self, event):
        """Given: clear the list and reset state (player_x back to road-centre)."""
        if not self.game_over:
            return
        for obs in self.obstacles:
            self.canvas.delete(obs["item"])
        self.obstacles = []
        self.score = 0
        self.speed = BASE_SPEED
        self.player_x = SIDE + (ROAD_W - CAR_WIDTH) / 2
        self.keys = set()
        self.game_over = False
        self.distance_since_spawn = MIN_GAP
        self.update_player_position()
        self.canvas.delete("gameover")
        self.canvas.itemconfig(self.score_text, text="Score: 0")
        self.game_loop()

    def init_scenery(self):
        """Fill the roadside scenery list (decoration only — never collides)."""
        self.scenery = []
        for k in range(SCENERY_COUNT):
            y = k * (HEIGHT // SCENERY_COUNT)
            left = self.canvas.create_rectangle(8, y, 18, y + SCENERY_H, fill="#2e7d32")
            right = self.canvas.create_rectangle(WIDTH - 18, y, WIDTH - 8, y + SCENERY_H,
                                                 fill="#2e7d32")
            self.scenery.append(left)
            self.scenery.append(right)

    def move_scenery(self):
        """Scroll the scenery (parallax) and wrap it back to the top."""
        rate = max(1, self.speed // 2)
        for s in self.scenery:
            self.canvas.move(s, 0, rate)
            x1, y1, x2, y2 = self.canvas.coords(s)
            if y1 > HEIGHT:
                self.canvas.move(s, 0, -(HEIGHT + (y2 - y1)))

    def game_loop(self):
        """One heartbeat: move, scroll scenery, fair-spawn, AABB-collide, score & ramp."""
        if self.game_over:
            return
        self.update_player_position()
        self.move_scenery()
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