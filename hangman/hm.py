import random
import os

words = ["apple", "banana", "orange", "strawberry", "mango"]


def drawHangman(mistakes: int):
    stages = [
        [
            " __________",
            " |/       |",
            " |         ",
            " |         ",
            " |         ",
            "/|\\",
        ],
        [
            " __________",
            " |/       |",
            " |        0",
            " |         ",
            " |         ",
            "/|\\",
        ],
        [
            " __________",
            " |/       |",
            " |        0",
            " |        |",
            " |         ",
            "/|\\",
        ],
        [
            " __________",
            " |/       |",
            " |        0",
            " |       /|",
            " |         ",
            "/|\\",
        ],
        [
            " __________",
            " |/       |",
            " |        0",
            " |       /|\\",
            " |         ",
            "/|\\",
        ],
        [
            " __________",
            " |/       |",
            " |        0",
            " |       /|\\",
            " |       ( ",
            "/|\\",
        ],
        [
            " __________",
            " |/       |",
            " |        0",
            " |       /|\\",
            " |       ( )",
            "/|\\",
        ],
    ]

    stage = stages[min(mistakes, len(stages) - 1)]
    for line in stage:
        print(line)


def updateProgress(progress: list, word: str, guess: str, tries: int) -> str:
    charPresent = False
    for char in range(len(word)):
        if guess == word[char]:
            progress[char] = guess
            charPresent = True
    
    if not charPresent:
        tries += 1

    return "".join(progress), tries


def main():
    word = words[random.randint(0, len(words) - 1)]
    progress = f"{'-'*len(word)}"
    tries = 0

    playing = True
    while playing:
        os.system('clear')
        if progress == word:
            print("\nYou win!!")
            drawHangman(tries)
            print(f"Tries: {tries}")
            print(f"Word: {progress}")
            break
        elif tries >= 6:
            print(f"\nYou lose... the word was \"{word}\"")
            drawHangman(tries)
            print(f"Tries: {tries}")
            print(f"Word: {progress}")
            break

        drawHangman(tries)
        print(f"Tries: {tries}")
        print(f"Word: {progress}")

        valid = False
        while not valid:
            guess = input("\nPlease enter your guess letter: ")
            if len(guess) > 1 or len(guess) <= 0 or not guess.isalpha():
                print("Please enter a single character.")
            else:
                valid = True

        progress, tries = updateProgress(progress=list(progress), word=word, guess=guess, tries=tries)


if __name__ == "__main__":
    main()
