# play_song.py — 音讯延伸（选用，需自己装 pydub / pygame / ffmpeg）
# 沿用 music_box 的 NOTE_FREQ 与 load_song；把"印字"换成"发声"。
import math, io, json
from pydub import AudioSegment
import pygame

NOTE_FREQ = {"C4":261.63,"D4":293.66,"E4":329.63,"F4":349.23,"G4":392.00,
             "A4":440.00,"B4":493.88,"C5":523.25,"0":0.0}
SR = 44100
pygame.mixer.init(frequency=SR, size=-16, channels=1)

def tone(freq, ms):
    if freq == 0.0:
        return AudioSegment.silent(duration=ms, frame_rate=SR)
    n = int(SR * ms / 1000.0)
    buf = bytearray()
    for i in range(n):
        t = i / SR
        s = int(28000 * math.sin(2 * math.pi * freq * t))
        buf += s.to_bytes(2, "little", signed=True)
    return AudioSegment(data=bytes(buf), sample_width=2, frame_rate=SR, channels=1)

with open("songs.json", "r", encoding="utf-8") as f:
    song = json.load(f)["twinkle_twinkle"]

beat = 400
full = AudioSegment.silent(duration=0, frame_rate=SR)
for note, beats in song:
    full += tone(NOTE_FREQ.get(note, 0.0), beats * beat)   # 主时钟思路：按拍接
sound = pygame.mixer.Sound(full.export(format="wav"))
sound.play()
while pygame.mixer.get_busy():
    pygame.time.Clock().tick(10)