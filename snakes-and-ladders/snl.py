import random, os, time

gridSize = 9
snakeCount = 4
ladderCount = 4

playerCount = 3

RESET = "\033[0m"
BOLD = "\033[1m"
DIM = "\033[2m"
RED = "\033[91m"
GREEN = "\033[92m"
YELLOW = "\033[93m"
CYAN = "\033[96m"
MAGENTA = "\033[95m"

PLAYER_COLORS = [CYAN, MAGENTA, YELLOW, GREEN]


def genBoard():
    board = [[" " for _ in range(gridSize)] for _ in range(gridSize)]
    snakes = []
    ladders = []

    while len(snakes) < snakeCount:
        r = random.randint(1, gridSize - 1)
        c = random.randint(0, gridSize - 1)
        if (r, c) != (gridSize - 1, gridSize - 1) and board[r][c] == " ":
            board[r][c] = "S"
            snakes.append((r, c))

    while len(ladders) < ladderCount:
        r = random.randint(0, gridSize - 2)
        c = random.randint(1, gridSize - 1)
        if board[r][c] == " ":
            board[r][c] = "L"
            ladders.append((r, c))

    return snakes, ladders


def format_cell(row: int, col: int, players: list, snakes: list, ladders: list) -> str:
    cell_num = row * gridSize + col + 1

    here = [i for i, pos in enumerate(players) if divmod(pos, gridSize) == (row, col)]

    if len(here) > 1:
        return f"{BOLD}{YELLOW} P1+{len(here)-1} {RESET}"
    elif len(here) == 1:
        p = here[0]
        color = PLAYER_COLORS[p % len(PLAYER_COLORS)]
        return f"{BOLD}{color}  P{p + 1}  {RESET}"
    elif (row, col) in snakes:
        return f"{RED}  S   {RESET}"
    elif (row, col) in ladders:
        return f"{GREEN}  L   {RESET}"
    elif cell_num == gridSize * gridSize:
        return f"{BOLD}{YELLOW} GOAL {RESET}"
    else:
        return f"{DIM}{cell_num:^6}{RESET}"


def drawBoard(
    players: list,
    snakes: list,
    ladders: list,
    add: int = 0,
    sub: int = 0,
    playerNumber: int = 0,
) -> int:
    board = [[" " for b in range(gridSize)] for a in range(gridSize)]
    currentRowPlayer, currentColPlayer = divmod(players[playerNumber], gridSize)
    board[currentRowPlayer][currentColPlayer] = " "

    players[playerNumber] += add
    players[playerNumber] -= sub

    print("┌" + "┬".join("─" * 6 for _ in range(gridSize)) + "┐")

    for row in range(gridSize - 1, -1, -1):
        cols = range(gridSize - 1, -1, -1) if row % 2 != 0 else range(gridSize)
        row_str = "│".join(
            format_cell(row, col, players, snakes, ladders) for col in cols
        )
        print(f"│{row_str}│")

        if row > 0:
            print("├" + "┼".join("─" * 6 for _ in range(gridSize)) + "┤")

    print("└" + "┴".join("─" * 6 for _ in range(gridSize)) + "┘")

    # for row in range(gridSize - 1, -1, -1):
    #     if row % 2 != 0:
    #         print(board[row][::-1])
    #     else:
    #         print(board[row])

    print()
    return players


def checkPos(playerPos: int, snakes: list, ladders: list) -> int:
    rowPlayer, colPlayer = divmod(playerPos, gridSize)

    for s in range(snakeCount):
        if rowPlayer == snakes[s][0] and colPlayer == snakes[s][1]:
            return 1

    for l in range(ladderCount):
        if rowPlayer == ladders[l][0] and colPlayer == ladders[l][1]:
            return 2

    else:
        return 0


def main():
    playing = True
    players = [0 for i in range(playerCount)]
    goal = gridSize * gridSize - 1

    snakes, ladders = genBoard()

    print("Welcome to snakes and ladders!!")
    drawBoard(players=players, snakes=snakes, ladders=ladders)

    while playing:
        for player in range(playerCount):
            input("\nPress any key to roll your dice...\n")

            roll = random.randint(1, 6)
            print(f"You rolled a {roll}")

            if not (players[player] + roll) >= gridSize * gridSize:
                for i in range(roll):
                    os.system("clear")
                    players = drawBoard(
                        players=players,
                        snakes=snakes,
                        ladders=ladders,
                        add=1,
                        playerNumber=player,
                    )
                    print(f"You rolled a {roll}")

                    if players[player] == goal:
                        print(f"\nPlayer {player} wins!!")
                        playing = False

                    time.sleep(0.2)

                snakeOrLadder = checkPos(players[player], snakes, ladders)

                if snakeOrLadder == 1:
                    print("You landed on a snake... Move back 3 spots")
                    time.sleep(1)
                    for i in range(3):
                        os.system("clear")
                        players = drawBoard(
                            players=players,
                            snakes=snakes,
                            ladders=ladders,
                            sub=1,
                            playerNumber=player,
                        )
                        print("You landed on a snake... Move back 3 spots")
                        time.sleep(0.2)

                elif snakeOrLadder == 2:
                    print("You landed on a ladder!! Move forward 5 spots")
                    time.sleep(1)
                    for i in range(5):
                        os.system("clear")
                        players = drawBoard(
                            players=players,
                            snakes=snakes,
                            ladders=ladders,
                            add=1,
                            playerNumber=player,
                        )
                        print("You landed on a ladder!! Move forward 5 spots")
                        time.sleep(0.2)

            else:
                print(f"You need a {(gridSize*gridSize)-players[player]} to win...")


if __name__ == "__main__":
    main()
