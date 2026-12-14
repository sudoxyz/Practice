import random


class Stats:
    win = 0
    loss = 0
    draw = 0


def decideWin(player: str, computer: str) -> int:
    if player == computer:
        return -1
    if (
        (player == "r" and computer == "s")
        or (player == "p" and computer == "r")
        or (player == "s" and computer == "p")
    ):
        return 1
    else:
        return 0


def computerTurn() -> str:
    choices = ["r", "p", "s"]
    return choices[random.randint(0, 2)]


def charToWord(char) -> str:
    if char.lower() == "r":
        return "Rock"
    elif char.lower() == "p":
        return "Paper"
    elif char.lower() == "s":
        return "Scissors"
    else:
        return ""


def main():
    playing = True

    while playing:
        print(f"{Stats.win} Wins | {Stats.loss} Losses | {Stats.draw} Draws")
        valid = False
        while valid == False:
            player = input("(R)ock, (P)aper, or (S)issors?: ")
            if (len(player) > 1 or len(player) <= 0) or (
                player.lower() != "r"
                and player.lower() != "p"
                and player.lower() != "s"
            ):
                print("Enter a valid move...")
            else:
                valid = True

        computer = computerTurn()

        if decideWin(player=player, computer=computer) == -1:
            print(f"{charToWord(computer)} vs {charToWord(player)} | Draw...")
            Stats.draw += 1
        elif decideWin(player=player, computer=computer) == 0:
            print(f"{charToWord(computer)} vs {charToWord(player)} | You lose...")
            Stats.loss += 1
        elif decideWin(player=player, computer=computer) == 1:
            print(f"{charToWord(computer)} vs {charToWord(player)} | You win!!")
            Stats.win += 1

        playAgain = input("\nWould you like to play again? (y/n): ")
        print()
        if playAgain.lower() == "n":
            playing = False


if __name__ == "__main__":
    main()
