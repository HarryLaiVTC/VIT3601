def load_high_score(filename):            # (1) 補回行尾的冒號 :
    try:
        f = open(filename, "r")
        text = f.read()
        f.close()
        high = int(text)
    except (FileNotFoundError, ValueError):  # (2) 接對型別：檔案不在或不是數字都當 0
        high = 0
    return high


def save_high_score(filename, score):
    f = open(filename, "w")
    f.write(str(score))                   # (3) write 只收字串，先 str(score)
    f.close()


score = 120
high = load_high_score("highscore.txt")
print("High score was " + str(high))
if score > high:
    high = score
    save_high_score("highscore.txt", high)
    print("New high score! " + str(high))
else:
    print("No new high score.")
print("High score now " + str(high))

