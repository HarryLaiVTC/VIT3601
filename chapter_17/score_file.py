# score_file.py — 共用计分档（Ch17）：填好两个函数即可
def save_score(filename, name, score):
    f = open(filename, "a")                       # append：加在末尾，不盖掉旧的
    f.write(name + "," + str(score) + "\n")        # write 只收字串，分数先 str()
    f.close()


def load_scores(filename):
    try:
        f = open(filename, "r")
        text = f.read()
        f.close()
    except FileNotFoundError:
        return []                                 # 第一次跑：还没档案 -> 空排行榜
    records = []
    for line in text.splitlines():                # 一行一笔
        parts = line.split(",")                   # -> [名字, 分数]
        name = parts[0]
        score = int(parts[1])                     # 分数栏是字串 -> int
        records.append((score, name))             # 分数放前面，排序才按分数
    records.sort(reverse=True)                    # 由高分到低分
    return records


save_score("scores.csv", "Amy", 120)
save_score("scores.csv", "Ben", 80)
save_score("scores.csv", "Cathy", 95)

print("Top scores:")
for score, name in load_scores("scores.csv")[:3]:
    print(name, score)