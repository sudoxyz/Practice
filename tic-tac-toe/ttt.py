import random, os


class Stats:
    wins = 0
    losses = 0
    draws = 0
    rounds = 0


def drawGrid(grid: list) -> None:
    print(f"""
    ___1___ ___2___ ___3___
    |     | |     | |     |
    |  {grid[0][0]}  | |  {grid[0][1]}  | |  {grid[0][2]}  |
    |_____| |_____| |_____|

    ___4___ ___5___ ___6___
    |     | |     | |     |
    |  {grid[1][0]}  | |  {grid[1][1]}  | |  {grid[1][2]}  |
    |_____| |_____| |_____|

    ___7___ ___8___ ___9___
    |     | |     | |     |
    |  {grid[2][0]}  | |  {grid[2][1]}  | |  {grid[2][2]}  |
    |_____| |_____| |_____|
    
    """)


def drawStats() -> None:
    print(
        f"{Stats.wins} Wins | {Stats.losses} Losses | {Stats.draws} Draws | {Stats.rounds} Rounds"
    )


def decideWin(grid: list) -> int:
    for row in range(0, 3):
        if grid[row][0] == grid[row][1] and grid[row][0] == grid[row][2]:
            if grid[row][0] == "X":
                return 1
            elif grid[row][0] == "O":
                return 0

    for col in range(0, 3):
        if grid[0][col] == grid[1][col] and grid[0][col] == grid[2][col]:
            if grid[0][col] == "X":
                return 1
            elif grid[0][col] == "O":
                return 0

    if grid[0][0] == grid[1][1] and grid[0][0] == grid[2][2]:
        if grid[0][0] == "X":
            return 1
        elif grid[0][0] == "O":
            return 0

    if grid[0][2] == grid[1][1] and grid[0][2] == grid[2][0]:
        if grid[0][2] == "X":
            return 1
        elif grid[0][2] == "O":
            return 0

    occupied = 0
    for row in range(0, 3):
        for col in range(0, 3):
            if grid[row][col] != " ":
                occupied += 1

    if occupied == 9:
        return -1
    else:
        return 2


def computerFindMove(
    grid: list, r1: int, c1: int, r2: int, c2: int, r3: int, c3: int, target: str
) -> bool:
    a = grid[r1][c1]
    b = grid[r2][c2]
    c = grid[r3][c3]

    if a == target and b == target and c == " ":
        grid[r3][c3] = "O"
        return True
    if a == target and c == target and b == " ":
        grid[r2][c2] = "O"
        return True
    if b == target and c == target and a == " ":
        grid[r1][c1] = "O"
        return True
    return False


def computerChoice(grid: list) -> None:
    targets = ["O", "X"]
    for t in range(0, 2):
        mark = targets[t]
        for i in range(0, 3):
            if computerFindMove(grid, i, 0, i, 1, i, 2, mark):
                return
            if computerFindMove(grid, 0, i, 1, i, 2, i, mark):
                return
        if computerFindMove(grid, 0, 0, 1, 1, 2, 2, mark):
            return
        if computerFindMove(grid, 0, 2, 1, 1, 2, 0, mark):
            return

    while True:
        row = random.randint(0, 2)
        col = random.randint(0, 2)

        if grid[row][col] == " ":
            grid[row][col] = "O"
            return


def main():
    playing = True
    keepPlaying = True

    while keepPlaying:
        grid = [[" ", " ", " "], [" ", " ", " "], [" ", " ", " "]]

        os.system("clear")
        drawStats()
        print("\nIt's your turn!!")
        drawGrid(grid)

        while playing:
            status = ""
            playerTurn = True

            while playerTurn:
                valid = False
                while not valid:
                    position = int(input("Enter grid number: "))
                    if position > 9 or position <= 0:
                        print("Enter a grid number from 1-9")

                    row, col = divmod(position - 1, 3)

                    if grid[row][col] != " ":
                        print("Grid spot already claimed!!")
                    else:
                        grid[row][col] = "X"
                        valid = True
                        playerTurn = False

            os.system("clear")

            result = decideWin(grid)
            if result == 2:
                computerChoice(grid)
                result = decideWin(grid)
            if result == 1:
                status = "You win!!"
                Stats.wins += 1
                Stats.rounds += 1
                playing = False
            elif result == 0:
                status = "You lose..."
                Stats.losses += 1
                Stats.rounds += 1
                playing = False
            elif result == -1:
                status = "Draw..."
                Stats.draws += 1
                Stats.rounds += 1
                playing = False
            else:
                status = "It's your turn!!"
                playerTurn = True

            drawStats()
            print(f"\n{status}")
            drawGrid(grid=grid)

        kp = input("Keep playing? (y/n): ")
        if kp.lower == "n":
            keepPlaying = False
        else:
            playing = True


if __name__ == "__main__":
    main()
