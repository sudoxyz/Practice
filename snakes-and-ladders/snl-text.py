import random, os, time

gridSize = 9
snakeCount = 6
ladderCount = 6
snakeMove = 8
ladderMove = 10

playerCount = 2

def genBoard() -> list:
    board = [[" " for b in range(gridSize)] for a in range(gridSize)]
    snakes = [[0, 0] for a in range(snakeCount)]
    ladders = [[0, 0] for a in range(ladderCount)]

    for snake in range(snakeCount):
        while True:
            snakeRow = random.randint(1, gridSize - 1)
            snakeCol = random.randint(0, gridSize - 1)
            if (
                snakeRow != gridSize
                and snakeCol != gridSize
                and board[snakeRow][snakeCol] != "S"
            ):
                board[snakeRow][snakeCol] = "S"
                snakes[snake] = snakeRow, snakeCol
                break

    for ladder in range(ladderCount):
        while True:
            ladderRow = random.randint(0, gridSize - 2)
            ladderCol = random.randint(1, gridSize - 1)
            if (
                board[ladderRow][ladderCol] != "S"
                and board[ladderRow][ladderCol] != "L"
            ):
                board[ladderRow][ladderCol] = "L"
                ladders[ladder] = ladderRow, ladderCol
                break

    return snakes, ladders


def format_cell(row: int, col: int, players: list, snakes: list, ladders: list) -> str:
    cell_num = row * gridSize + col + 1

    here = [i for i, pos in enumerate(players) if divmod(pos, gridSize) == (row, col)]

    if len(here) > 1:
        return f" P1+{len(here)-1} "
    elif len(here) == 1:
        p = here[0]
        return f"  P{p + 1}  "
    elif (row, col) in snakes:
        return f"  SN  "
    elif (row, col) in ladders:
        return f"  LA  "
    elif cell_num == gridSize * gridSize:
        return f" GOAL "
    else:
        # return f"{cell_num:^6}"
        return f"      "


def drawBoard(
    players: list,
    snakes: list,
    ladders: list,
    add: int = 0,
    sub: int = 0,
    playerNumber: int = 0,
) -> int:
    board = [["" for b in range(gridSize)] for a in range(gridSize)]
    currentRowPlayer, currentColPlayer = divmod(players[playerNumber], gridSize)
    board[currentRowPlayer][currentColPlayer] = " "

    players[playerNumber] += add
    players[playerNumber] -= sub

    for a in range(playerCount):
        board[players[a] // gridSize][players[a] % gridSize] += f"{a+1}"

    for snake in range(snakeCount):
        if board[snakes[snake][0]][snakes[snake][1]] != str(playerNumber):
            board[snakes[snake][0]][snakes[snake][1]] = "S"
    for ladder in range(ladderCount):
        if board[ladders[ladder][0]][ladders[ladder][1]] != str(playerNumber):
            board[ladders[ladder][0]][ladders[ladder][1]] = "L"

    print("┌" + "┬".join("─" * 6 for _ in range(gridSize)) + "┐")
    for row in range(gridSize - 1, -1, -1):
        cols = range(gridSize - 1, -1, -1) if row % 2 != 0 else range(gridSize)
        rowText = "│".join(
            format_cell(row, col, players, snakes, ladders) for col in cols
        )
        print(f"│{rowText}│")
        if row > 0:
            print("├" + "┼".join("─" * 6 for _ in range(gridSize)) + "┤")

    print("└" + "┴".join("─" * 6 for _ in range(gridSize)) + "┘")
    print(" | ".join(f"P{playerNum+1} {players[playerNum]}/{gridSize*gridSize}" for playerNum in range(playerCount)))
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
    print(players)
    goal = gridSize * gridSize - 1

    snakes, ladders = genBoard()

    print("Welcome to snakes and ladders!!")
    print(f"Snake (SN): Move back {snakeMove} spaces | Ladder (LA): Move forward {ladderMove} spaces | Goal: {gridSize*gridSize}")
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
                    print(f"You landed on a snake... Move back {snakeMove} spots")
                    time.sleep(1)
                    for i in range(snakeMove):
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
                    print(f"You landed on a ladder!! Move forward {ladderMove} spots")
                    time.sleep(1)
                    for i in range(ladderMove):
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
