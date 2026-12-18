import sqlite3


def add_score(conn, name, score):                              # (1) 補回行尾的冒號 :
    conn.execute(
        "INSERT INTO scores (name, score) VALUES (?, ?)",
        (name, score),                                         # (2) 值要用 tuple (name, score)
    )
    conn.commit()


def show_scores(conn):
    rows = conn.execute(
        "SELECT name, score FROM scores ORDER BY score DESC"    # (3) 表名是 scores，不是 score
    ).fetchall()
    for name, score in rows:
        print(name + ": " + str(score))


conn = sqlite3.connect("scores.db")
conn.execute("CREATE TABLE IF NOT EXISTS scores (id INTEGER PRIMARY KEY, name TEXT, score INTEGER)")
add_score(conn, "Ada", 120)
add_score(conn, "Ben", 90)
print("Leaderboard:")
show_scores(conn)
conn.close()