#include <ctype.h>
#include <ncurses.h>
#include <stdbool.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

#define STATUS_BOX_Y 1
#define HANGMAN_BOX_Y 5
#define LETTERS_BOX_X 43

#define MAXTRIES 6

#define UI_WIDTH 76

// Make struct for letters panel
typedef struct {
  char letter;
  bool used;
} Alphabet;

// Stats
typedef struct {
  int wins;
  int losses;
} GameStats;

// Init stats
GameStats = {.wins = 0, .losses = 0};

// Words that can be chosen
const char *words[] = {"banana", "tree", "school", "gorilla"};

// Draw bordered box
void drawBox(int y, int x, int height, int width) {
  mvaddch(y, x, ACS_ULCORNER);
  mvaddch(y, x + width - 1, ACS_URCORNER);
  mvaddch(y + height - 1, x, ACS_LLCORNER);
  mvaddch(y + height - 1, x + width - 1, ACS_LRCORNER);

  mvhline(y, x + 1, ACS_HLINE, width - 2);
  mvhline(y + height - 1, x + 1, ACS_HLINE, width - 2);

  mvvline(y + 1, x, ACS_VLINE, height - 2);
  mvvline(y + 1, x + width - 1, ACS_VLINE, height - 2);
}

// Checks if the guessed letter is in the word. If it is, the letter is added to
// the word process in the correct posision(s).
bool updateValidLetters(char guess, const char *selectedWord, char *progress) {
  size_t len = strlen(selectedWord);
  bool correct = false;
  for (size_t i = 0; i < len; i++) {
    if (selectedWord[i] == guess) {
      progress[i] = guess;
      correct = true;
    }
  }
  return correct;
}

void printAlphabet(const Alphabet letters[]) {
  // Outer container to the right of the hangman box
  drawBox(HANGMAN_BOX_Y, LETTERS_BOX_X, 20, 34);
  mvprintw(HANGMAN_BOX_Y, LETTERS_BOX_X + 2, " Letters ");

  // Draw 26 letters in a grid
  for (int l = 0; l < 26; l++) {
    int row = l / 6;
    int col = l % 6;
    int boxY = HANGMAN_BOX_Y + 2 + (row * 3);
    int boxX = LETTERS_BOX_X + 2 + (col * 5);

    drawBox(boxY, boxX, 3, 5);
    char display = letters[l].used ? ' ' : letters[l].letter;
    mvaddch(boxY + 1, boxX + 2, display);
  }
}

// Prints the hangman with progress based on the count of tries. Also prints the
// current progress of the word.
void printHangman(int tries, const char *validLetters) {
  const char *hangmanParts[6][2] = {
      {"      |", "  ____|____               "},
      {"      |            / \\   ", "      |           /   \\  "},
      {"      |           / | \\  ", "      |             |     "},
      {"      |             |     ", "      |            /|\\   "},
      {"      |/            |     ", "      |            ( )    "},
      {"      _______________     ", "      | /           |     "}};

  drawBox(HANGMAN_BOX_Y, 1, 20, 40);

  char triesText[20];
  snprintf(triesText, sizeof(triesText), " Tries: %d / 6 ", tries);
  int triesLeftPad = (40 - (int)strlen(triesText)) / 2;
  mvprintw(HANGMAN_BOX_Y, 1 + triesLeftPad, "%s", triesText);

  // int linesToDraw = ((tries < 0) ? 0 : (tries > 6 ? 6 : tries));

  // Center the 23-char wide drawing inside the 40-char box (1 + (40 - 23) / 2 =
  // 9)
  for (int i = 0; i < tries; i++) {
    mvprintw(HANGMAN_BOX_Y + (6 - i) * 2, 9, "%s", hangmanParts[i][0]);
    mvprintw(HANGMAN_BOX_Y + 1 + (6 - i) * 2, 9, "%s", hangmanParts[i][1]);
  }

  char validLettersText[36];
  snprintf(validLettersText, sizeof(validLettersText), "Word: %s",
           validLetters);
  int validLettersLeftPad = (40 - (int)strlen(validLettersText)) / 2;
  mvprintw(HANGMAN_BOX_Y + 17, 1 + validLettersLeftPad, "%s", validLettersText);
}

// Prints the game stats
void printStats(void) {
  char text[60];
  snprintf(text, sizeof(text), "Wins: %d | Losses: %d", stats.wins,
           stats.losses);
  int leftPad = (UI_WIDTH - (int)strlen(text)) / 2;

  drawBox(STATUS_BOX_Y, 1, 3, UI_WIDTH);
  mvprintw(STATUS_BOX_Y + 1, 1 + leftPad, "%s", text);
}

// Prints the dynamic status message
void printStatus(char *status) {
  drawBox(HANGMAN_BOX_Y + 20, 1, 3, UI_WIDTH);
  mvprintw(HANGMAN_BOX_Y + 21, 4, "%s", status);
}

// Draws all the UI elements
void drawUI(int tries, const Alphabet letters[], const char *validLetters,
            char *status) {
  clear();
  printStats();
  printHangman(tries, validLetters);
  printAlphabet(letters);
  printStatus(status);
  refresh();
}

// Main gameplay function
void play(void) {
  bool keepPlaying = true;

  while (keepPlaying) {
    char status[100] = "";
    size_t wordCount = sizeof(words) / sizeof(words[0]);
    const char *selectedWord = words[rand() % wordCount];

    size_t wordLen = strlen(selectedWord);
    char validLetters[wordLen + 1];
    memset(validLetters, '_', wordLen);
    validLetters[wordLen] = '\0';

    int tries = 0;

    Alphabet letters[26];
    for (int i = 0; i < 26; i++) {
      letters[i].letter = (char)('A' + i);
      letters[i].used = false;
    }

    while (true) {
      snprintf(status, sizeof(status), "Press a letter key to guess...");
      drawUI(tries, letters, validLetters, status);

      if (strcmp(validLetters, selectedWord) == 0) {
        stats.wins++;
        snprintf(status, sizeof(status),
                 "You win! The word was: %s. Play again? (y/n)", selectedWord);
        break;
      }
      if (tries >= MAXTRIES) {
        stats.losses++;
        snprintf(status, sizeof(status),
                 "Game over! The word was: %s. Play again? (y/n)",
                 selectedWord);
        break;
      }

      int ch = getch();
      if (!isalpha(ch)) {
        continue; // Ignore non-letter keys
      }

      char upper = (char)toupper(ch);
      char lower = (char)tolower(ch);
      int idx = upper - 'A';

      if (letters[idx].used) {
        continue; // Already guessed this letter
      }
      letters[idx].used = true;

      bool correct = updateValidLetters(lower, selectedWord, validLetters);
      if (!correct) {
        tries++;
      }
    }

    // Show final board with combined win/loss + play again prompt
    drawUI(tries, letters, validLetters, status);

    while (true) {
      int yn = tolower(getch());
      if (yn == 'y') {
        keepPlaying = true;
        break;
      }
      if (yn == 'n') {
        keepPlaying = false;
        break;
      }
    }
  }
}

int main(void) {
  srand((unsigned int)time(NULL));

  // Init ncurses
  initscr();
  cbreak();
  noecho();
  curs_set(0);
  keypad(stdscr, TRUE);

  play();

  endwin();
  return 0;
}
