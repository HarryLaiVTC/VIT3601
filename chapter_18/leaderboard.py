# leaderboard.py — 共用排行榜模組（Ch18）
# 三款专案（Car Dodge / 打字 / 节奏）都会 import 这支：add_score 存一笔、top_scores 取前几名。
import sqlite3

DB_FILE = "leaderboard.db"   # 三款专案共用的资料库档（不存在会自动新建）

# 跑一次就好：确保资料表存在（IF NOT EXISTS 让它可一再 import）
_setup = sqlite3.connect(DB_FILE)
_setup.execute(
    "CREATE TABLE IF NOT EXISTS scores "
    "(id INTEGER PRIMARY KEY, name TEXT, score INTEGER)"
)
_setup.commit()
_setup.close()


def add_score(name, score):
    conn = sqlite3.connect(DB_FILE)
    conn.execute("INSERT INTO scores (name, score) VALUES (?, ?)", (name, score))
    conn.commit()
    conn.close()


def top_scores(n):
    conn = sqlite3.connect(DB_FILE)
    rows = conn.execute(
        "SELECT name, score FROM scores ORDER BY score DESC LIMIT ?", (n,)
    ).fetchall()
    conn.close()
    return rows


# ---- demo main (given): save a few records, then show the top three ----
add_score("Amy", 120)
add_score("Ben", 80)
add_score("Cathy", 95)

print("Top scores:")
for name, score in top_scores(3):
    print(name, score)