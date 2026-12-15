import os
import random
import time
import threading

size = 30
co = None
round_active = False

def loadStats():
    stats = {"money": 1000.0, "bet": 0.0, "wins": 0, "losses": 0}
    
    while True:
        try:
            with open("stats.txt", "r") as f:
                statFile = f.readlines()
                stats = {"money": float(statFile[0]), "bet": float(statFile[1]), "wins": int(statFile[2]), "losses": int(statFile[3])}
                f.close()
                return stats
        except FileNotFoundError:
            writeStats(stats)
        

def writeStats(stats):
    with open("stats.txt", "w") as f:
        f.write(f"{stats["money"]}\n{stats["bet"]}\n{stats["wins"]}\n{stats["losses"]}")
        f.close()


def cashOut():
    global co, round_active
    while True:
        if round_active:
            co = input()

def printStats(stats):
    print(f"{stats["wins"]} Wins | {stats["losses"]} Losses")

def getMult():
    return random.uniform(size / 100, size / 10)


def drawScreen(screen, pos, crash=False):
    os.system("cls" if os.name == "nt" else "clear")

    grid_pos = min(pos, size - 1)
    row = (size - 1) - grid_pos
    col = grid_pos
    
    if crash:
        screen[row][col] = f"* * * * *"
        screen[row-1][col] = f"* {pos/10:.2f}x *"   
        screen[row-2][col] = f"* * * * *" 
    else:
        screen[row][col] = f"/ {pos/10:.2f}x"

    print("".join("_"*len(screen)))
    for r in screen:
        print("".join(r))

    if not crash:
        screen[row][col] = "/"
        print("\n[Press ENTER to Cash Out!]")


def main():
    stats = loadStats()
    global co, round_active

    cashoutThread = threading.Thread(target=cashOut, daemon=True)
    cashoutThread.start()

    while stats["money"] >= 1:
        screen = [[" " for _ in range(size)] for _ in range(size)]
        printStats(stats)
        try:
            print(f"\nBalance: £{stats['money']:.2f}")
            bet = input("Enter bet ('q' to quit): ")
            if bet == 'q':
                return
            else:
                bet = float(bet)

            if 1 <= bet <= stats["money"]:
                stats["money"] -= bet
                stats["bet"] = bet
                mult = getMult()

                co = None
                round_active = True

                max_steps = int(mult * 10)
                for pos in range(max_steps):
                    if co is not None:
                        drawScreen(screen, pos)
                        round_active = False
                        payout = stats["bet"] * (pos / 10)
                        stats["money"] += payout
                        stats["wins"] += 1
                        writeStats(stats)
                        print(
                            f"\nYou cashed out at {pos/10:.2f}x (Payout: £{payout:.2f} / Bet: {stats['bet']})"
                        )
                        break

                    drawScreen(screen, pos)
                    time.sleep(0.2)
                else:
                    round_active = False
                    drawScreen(screen, pos, True)
                    print(f"\nCrashed at {max_steps/10:.2f}x! (-£{stats['bet']:.2f})")
                    stats["bet"] = 0
                    stats["losses"] += 1
                    writeStats(stats)
            else:
                print(f"Bet must be between £1.00 and £{stats['money']:.2f}.")

        except ValueError:
            print("Invalid input. Enter a number (e.g. 50.00).")

    print("\nGame Over! You're out of money.")


if __name__ == "__main__":
    main()
