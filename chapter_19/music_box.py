# music_box.py — 音乐盒（Ch19，选用）
# 读谱(json.load) + 主时钟(perf_counter)：把每个音该在第几毫秒响排准、不漂移。
import json
import time

# 音名 -> 频率(Hz)：查音用 .get；"0" 是休止(不发声)
NOTE_FREQ = {
    "C4": 261.63, "D4": 293.66, "E4": 329.63, "F4": 349.23,
    "G4": 392.00, "A4": 440.00, "B4": 493.88, "C5": 523.25,
    "0": 0.0,
}


def load_song(filename, key):
    with open(filename, "r", encoding="utf-8") as f:
        all_songs = json.load(f)
    return all_songs[key]


def play_timeline(song, beat_ms):
    start = time.perf_counter()
    elapsed = 0.0
    for note, beats in song:
        target = start + elapsed / 1000.0
        remaining = target - time.perf_counter()
        if remaining > 0:
            time.sleep(remaining)
        freq = NOTE_FREQ.get(note, 0.0)
        print(f"{note}  {freq:.2f} Hz  start {int(elapsed)} ms")
        elapsed = elapsed + beats * beat_ms

# ---- demo main (given): load a song, then print its drift-free schedule ----
song = load_song("songs.json", "twinkle_twinkle")
play_timeline(song, beat_ms=400)