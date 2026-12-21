# car_dodge.py — Ch20: the COMPLETE Car Dodge with looping BGM.
# This is the whole game, given ready to run (no blanks to fill).
# It bolts together the five chapters of Section 2:
#   Ch15 engine spine  +  Ch16 many obstacles / fair spawn / ramp
#   +  Ch17 name entry  +  Ch18 leaderboard  +  Ch19 music & master clock.
# Required files in the same folder: leaderboard.py (Ch18), songs.json (Ch19).
# If winsound is missing (non-Windows) or songs.json is absent, the game
# simply runs in SILENT mode — it never crashes over audio.
import tkinter as tk
import random
import json
import math
import wave
import struct

try:
    import winsound                      # Windows-only; absent on Linux/Mac
except ImportError:
    winsound = None

try:
    from leaderboard import add_score, top_scores   # Ch18 shared module
    HAS_LEADERBOARD = True
except ImportError:
    HAS_LEADERBOARD = False

WIDTH, HEIGHT = 300, 500
LANE_COUNT = 3
LANE_WIDTH = WIDTH // LANE_COUNT
CAR_WIDTH, CAR_HEIGHT = 40, 60
PLAYER_Y = 420
TICK_MS = 30
BASE_SPEED, MAX_SPEED = 6, 12
MIN_GAP = 150                           # px of travel between two spawns
FAIRNESS_BAND = 150                     # a car whose top edge is above this is "near the top"

# ---- Ch19: note -> frequency, and BGM synthesis (stdlib only) ----
NOTE_FREQ = {"C4": 261.63, "D4": 293.66, "E4": 329.63, "F4": 349.23,
             "G4": 392.00, "A4": 440.00, "B4": 493.88, "C5": 523.25, "0": 0.0}
SR = 22050                             # samples per second of the WAV we build
BEAT_MS = 400                          # same beat as the Ch19 music box


def build_bgm(songs_path, wav_path, key="twinkle_twinkle"):
    """Synthesize a WAV from songs.json (Ch19 master-clock idea, stdlib only).
    Returns the song's total length in milliseconds, so the game knows when
    to start the next loop."""
    with open(songs_path, "r", encoding="utf-8") as f:
        song = json.load(f)[key]
    frames = bytearray()
    total_ms = 0
    for note, beats in song:
        freq = NOTE_FREQ.get(note, 0.0)
        ms = beats * BEAT_MS
        total_ms += ms
        for i in range(int(SR * ms / 1000.0)):
            t = i / SR
            s = 0 if freq == 0.0 else int(20000 * math.sin(2 * math.pi * freq * t))
            frames += struct.pack("<h", s)     # one 16-bit little-endian sample
    with wave.open(wav_path, "w") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(bytes(frames))
    return total_ms


class CarGame:
    def __init__(self, root):
        self.root = root
        self.root.title("Car Dodge (Ch20)")
        self.canvas = tk.Canvas(root, width=WIDTH, height=HEIGHT, bg="#333333")
        self.canvas.pack()
        for lane in range(1, LANE_COUNT):
            self.canvas.create_line(lane * LANE_WIDTH, 0, lane * LANE_WIDTH, HEIGHT,
                                    fill="white", dash=(10, 10))
        # ---- Ch15/Ch16 state, all on self. ----
        self.player_lane = 1
        self.score = 0
        self.game_over = False
        self.speed = BASE_SPEED
        self.obstacles = []                    # list of {"item": id, "lane": int}
        self.distance_since_spawn = MIN_GAP    # first car spawns right away
        self.player = self.canvas.create_rectangle(0, PLAYER_Y, CAR_WIDTH,
                                                   PLAYER_Y + CAR_HEIGHT, fill="cyan")
        self.score_text = self.canvas.create_text(10, 10, anchor="w", fill="white",
                                                  text="Score: 0")
        self.update_player_position()
        # ---- Ch17/Ch18 name entry: built now, shown only on game over ----
        self.name_entry = tk.Entry(root)
        self.save_button = tk.Button(root, text="Save Score", command=self.on_save)
        # ---- keys ----
        self.root.bind("<Left>", self.move_left)
        self.root.bind("<Right>", self.move_right)
        self.root.bind("<space>", self.restart)
        # ---- Ch19: looping background music (silent fallback if unavailable) ----
        self.song_ms = 0
        self.start_bgm()
        self.game_loop()

    # ---- Ch15/Ch16 engine ----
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
        for obs in list(self.obstacles):   # iterate a COPY: we remove inside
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

    # ---- Ch17/Ch18: game over -> name entry -> leaderboard ----
    def show_game_over(self):
        self.canvas.create_text(WIDTH // 2, HEIGHT // 2 - 40, text="GAME OVER",
                                fill="red", font=("Arial", 28, "bold"), tags="gameover")
        self.canvas.create_text(WIDTH // 2, HEIGHT // 2,
                                text=f"Your score: {self.score}",
                                fill="white", font=("Arial", 14), tags="gameover")
        if HAS_LEADERBOARD:
            self.canvas.create_text(WIDTH // 2, HEIGHT // 2 + 30,
                                    text="Type your name, then Save:",
                                    fill="white", font=("Arial", 11), tags="gameover")
            self.name_entry.pack()
            self.save_button.pack()
        else:
            self.canvas.create_text(WIDTH // 2, HEIGHT // 2 + 30,
                                    text="Press SPACE to restart",
                                    fill="white", font=("Arial", 12), tags="gameover")

    def on_save(self):
        name = self.name_entry.get() or "Player"
        add_score(name, self.score)         # Ch18: store into leaderboard.db
        self.name_entry.pack_forget()
        self.save_button.pack_forget()
        self.canvas.delete("gameover")
        rows = top_scores(5)                # Ch18: read the top five back
        self.canvas.create_text(WIDTH // 2, HEIGHT // 2 - 40, text="Top Scores",
                                fill="yellow", font=("Arial", 18, "bold"),
                                tags="leaderboard")
        lines = "\n".join(f"{n}  {s}" for n, s in rows) or "(no scores yet)"
        self.canvas.create_text(WIDTH // 2, HEIGHT // 2 + 20, text=lines,
                                fill="white", font=("Arial", 12), tags="leaderboard")
        self.canvas.create_text(WIDTH // 2, HEIGHT // 2 + 90,
                                text="Press SPACE to restart",
                                fill="white", font=("Arial", 12), tags="leaderboard")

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
        self.name_entry.pack_forget()
        self.save_button.pack_forget()
        self.canvas.delete("gameover")
        self.canvas.delete("leaderboard")
        self.canvas.itemconfig(self.score_text, text="Score: 0")
        self.game_loop()

    # ---- Ch19: looping background music ----
    def start_bgm(self):
        if winsound is None:
            return                          # no audio on this OS -> silent mode
        try:
            self.song_ms = build_bgm("songs.json", "bgm.wav")
        except (FileNotFoundError, KeyError, ValueError):
            self.song_ms = 0                # no / broken songs.json -> silent
            return
        self.play_bgm()

    def play_bgm(self):
        if winsound is None or self.song_ms == 0:
            return
        winsound.PlaySound("bgm.wav", winsound.SND_FILENAME | winsound.SND_ASYNC)
        self.root.after(self.song_ms, self.play_bgm)   # loop on the master clock


if __name__ == "__main__":
    root = tk.Tk()
    CarGame(root)
    root.mainloop()