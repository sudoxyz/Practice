#include <ncurses.h>
#include <stdlib.h>
#include <time.h>
#include <string.h>

// What Y axis the board is drawn from
#define BOARD_START_Y 7
// What Y axis the controlls are drawn from
#define CONTROLS_START_Y (BOARD_START_Y + 17)

// Colours
#define PAIR_PLAYER 1 // Green (X)
#define PAIR_CPU 2    // Red (O)
#define PAIR_ACCENT 3 // Yellow (Highlights / Winning line)
#define PAIR_HEADER 4 // Cyan (Stats & Status boxes)
#define PAIR_BUTTON 5 // White/Bold (Controls)

// Button Struct
typedef struct
{
    const char *label;
    int y;
    int x;
} Button;

// Grid Struct
typedef struct
{
    char values[3][3];
    int coords[3][3][2];
} GameBoard;

// Stats Struct
typedef struct
{
    int wins;
    int losses;
    int draws;
} GameStats;

// Init Stats
GameStats stats = {
    .wins = 0,
    .losses = 0,
    .draws = 0};

// Checks if the button X & Y match with the mouse X & Y
bool isClicked(int bx, int by, int mx, int my)
{
    return (mx >= bx && mx < bx + 11 &&
            my >= by && my < by + 4);
}

// Checks if any rows, columns, or diagonals have three of the same values in a row
int decideWin(GameBoard board)
{
    for (int row = 0; row < 3; row++)
    {
        if (board.values[row][0] == board.values[row][1] && board.values[row][0] == board.values[row][2])
        {
            if (board.values[row][0] == 'X')
            {
                return 1;
            }
            else if (board.values[row][0] == 'O')
            {
                return 0;
            }
        }
    }
    for (int col = 0; col < 3; col++)
    {
        if (board.values[0][col] == board.values[1][col] && board.values[0][col] == board.values[2][col])
        {
            if (board.values[0][col] == 'X')
            {
                return 1;
            }
            else if (board.values[0][col] == 'O')
            {
                return 0;
            }
        }
    }

    if (board.values[0][0] == board.values[1][1] && board.values[0][0] == board.values[2][2])
    {
        if (board.values[0][0] == 'X')
        {
            return 1;
        }
        else if (board.values[0][0] == 'O')
        {
            return 0;
        }
    }

    if (board.values[0][2] == board.values[1][1] && board.values[0][2] == board.values[2][0])
    {
        if (board.values[0][2] == 'X')
        {
            return 1;
        }
        else if (board.values[0][2] == 'O')
        {
            return 0;
        }
    }

    int occupied = 0;
    for (int row = 0; row < 3; row++)
    {
        for (int col = 0; col < 3; col++)
        {
            if (board.values[row][col] != ' ')
            {
                occupied++;
            }
        }
    }

    if (occupied == 9)
    {
        return -1;
    }
    else
    {
        return 2;
    }
}

// Draw box with border
void drawBox(int y, int x, int height, int width)
{
    // Corners
    mvaddch(y, x, ACS_ULCORNER);
    mvaddch(y, x + width - 1, ACS_URCORNER);
    mvaddch(y + height - 1, x, ACS_LLCORNER);
    mvaddch(y + height - 1, x + width - 1, ACS_LRCORNER);

    // Top and bottom horizontal lines
    mvhline(y, x + 1, ACS_HLINE, width - 2);
    mvhline(y + height - 1, x + 1, ACS_HLINE, width - 2);

    // Left and right vertical lines
    mvvline(y + 1, x, ACS_VLINE, height - 2);
    mvvline(y + 1, x + width - 1, ACS_VLINE, height - 2);
}

// Print the game grid
void printBoard(GameBoard board)
{
    for (int row = 0; row < 3; row++)
    {
        for (int col = 0; col < 3; col++)
        {
            if (board.values[row][col] == 'X')
                attron(COLOR_PAIR(PAIR_PLAYER));
            else if (board.values[row][col] == 'O')
                attron(COLOR_PAIR(PAIR_CPU));

            int y = board.coords[row][col][0];
            int x = board.coords[row][col][1];

            drawBox(y, x, 5, 11);
            mvprintw(y + 2, x + 5, "%c", board.values[row][col]);

            if (board.values[row][col] == 'X')
                attroff(COLOR_PAIR(PAIR_PLAYER));
            else if (board.values[row][col] == 'O')
                attroff(COLOR_PAIR(PAIR_CPU));
        }
    }
}

// Print the "Play Again?" UI for when game ends
void printPlayAgain(Button controls[2])
{
    drawBox(CONTROLS_START_Y, 3, 3, 31);
    mvprintw(CONTROLS_START_Y + 1, 13, "Play Again?");

    for (int i = 0; i < 2; i++)
    {
        int len = (int)strlen(controls[i].label);
        int leftPad = (10 - len) / 2;

        drawBox(controls[i].y, controls[i].x, 3, 12);
        mvprintw(controls[i].y + 1, controls[i].x + 1 + leftPad, "%s", controls[i].label);
    }
}

// Print stats
void printStats()
{
    char text[50];
    snprintf(text, sizeof(text), "Wins: %d | Losses: %d | Draws: %d", stats.wins, stats.losses, stats.draws);
    int len = (int)strlen(text);
    int leftPad = (35 - len) / 2;

    drawBox(1, 1, 3, 37);
    mvprintw(2, 2 + leftPad, "%s", text);
}

// Print dynamic status
void printStatus(GameBoard board, char *status)
{
    int len = (int)strlen(status);
    int leftPad = (35 - len) / 2;

    drawBox(5, 1, 3, 37);
    mvprintw(6, 2 + leftPad, "%s", status);
}

// Print all the UI elements
void printUI(GameBoard board, Button controls[2], char *status, bool playAgain)
{
    clear();
    attron(COLOR_PAIR(PAIR_HEADER));
    printStats();
    attroff(COLOR_PAIR(PAIR_HEADER));
    printStatus(board, status);
    // attron(COLOR_PAIR(PAIR_BUTTON))
    printBoard(board);

    if (playAgain)
    {
        attron(COLOR_PAIR(PAIR_BUTTON));
        printPlayAgain(controls);
        attroff(COLOR_PAIR(PAIR_BUTTON));
    }
    refresh();
}

// Takes the coords for given check (e.g. row or column) and checks if there is a free space next to two taken spaces. If there is, the spot is then picked.
bool computerFindMoves(GameBoard *board, int r1, int c1, int r2, int c2, int r3, int c3, char target)
{
    char a = board->values[r1][c1];
    char b = board->values[r2][c2];
    char c = board->values[r3][c3];

    if (a == target && b == target && c == ' ')
    {
        board->values[r3][c3] = 'O';
        return true;
    }
    if (a == target && c == target && b == ' ')
    {
        board->values[r2][c2] = 'O';
        return true;
    }
    if (b == target && c == target && a == ' ')
    {
        board->values[r1][c1] = 'O';
        return true;
    }
    return false;
}

// Runs through twices: First time is a check to see if the computer can win, second time is to see if the computer can block a win.
// Priority is to win over blocking a win.
void computerChoice(GameBoard *board)
{
    char targets[2] = {'O', 'X'};
    for (int t = 0; t < 2; t++)
    {
        char mark = targets[t];
        for (int i = 0; i < 3; i++)
        {
            if (computerFindMoves(board, i, 0, i, 1, i, 2, mark))
                return; // Rows
            if (computerFindMoves(board, 0, i, 1, i, 2, i, mark))
                return; // Columns
        }
        if (computerFindMoves(board, 0, 0, 1, 1, 2, 2, mark))
            return; // Diagonal
        if (computerFindMoves(board, 0, 2, 1, 1, 2, 0, mark))
            return; // Anti diagonal
    }

    // If there are no oportunities to win, or block a win, a random unocupied space is picked.
    while (true)
    {
        int randRow = rand() % 3;
        int randCol = rand() % 3;

        if (board->values[randRow][randCol] == ' ')
        {
            board->values[randRow][randCol] = 'O';
            return;
        }
    }
}

void animateComputerTurn(GameBoard board, Button controls[2])
{
    const char *frames[] = {
        "Computer is thinking.",
        "Computer is thinking..",
        "Computer is thinking..."};

    for (int i = 0; i < 3; i++)
    {
        printUI(board, controls, (char *)frames[i], false);
        napms(220); // Pause 220ms per frame
    }
}

// Main gameplay function
void play(GameBoard board, Button controls[2])
{
    MEVENT event;
    bool keepPlaying = true;

    while (keepPlaying)
    {
        // Reset board and round state for a new game
        for (int row = 0; row < 3; row++)
            for (int col = 0; col < 3; col++)
                board.values[row][col] = ' ';

        char *status = "It's your turn!!";
        bool playerTurn = true;
        bool ongoing = true;

        printUI(board, controls, status, false);

        while (ongoing)
        {
            while (playerTurn)
            {
                int ch = getch();
                if (ch == KEY_MOUSE)
                {
                    if (getmouse(&event) == OK && (event.bstate & (BUTTON1_CLICKED | BUTTON1_PRESSED)))
                    {
                        for (int row = 0; row < 3; row++)
                        {
                            for (int col = 0; col < 3; col++)
                            {
                                if (isClicked(board.coords[row][col][1], board.coords[row][col][0], event.x, event.y))
                                {
                                    if (board.values[row][col] == 'X')
                                    {
                                        status = "You already have that box...";
                                        printUI(board, controls, status, false);
                                    }
                                    else if (board.values[row][col] == 'O')
                                    {
                                        status = "AI  already has that box...";
                                        printUI(board, controls, status, false);
                                    }
                                    else
                                    {
                                        board.values[row][col] = 'X';
                                        playerTurn = false;
                                    }
                                }
                            }
                        }
                    }
                }
            }

            int result = decideWin(board);

            if (result == 2)
            {
                animateComputerTurn(board, controls);
                computerChoice(&board);
                result = decideWin(board);
            }

            if (result == 1)
            {
                status = "You win!!";
                stats.wins++;
                ongoing = false;
            }
            else if (result == 0)
            {
                status = "You lose...";
                stats.losses++;
                ongoing = false;
            }
            else if (result == -1)
            {
                status = "Draw...";
                stats.draws++;
                ongoing = false;
            }
            else
            {
                status = "It's your turn!!";
                playerTurn = true;
            }

            printUI(board, controls, status, !ongoing);
        }

        // Wait for Yes / No control click
        bool answered = false;
        while (!answered)
        {
            int ch = getch();
            if (ch == KEY_MOUSE)
            {
                if (getmouse(&event) == OK && (event.bstate & (BUTTON1_CLICKED | BUTTON1_PRESSED)))
                {
                    for (int b = 0; b < 2; b++)
                    {
                        if (isClicked(controls[b].x, controls[b].y, event.x, event.y))
                        {
                            if (b == 0) // Start a new game
                            {
                                answered = true;
                            }
                            else if (b == 1) // Exit game
                            {
                                answered = true;
                                keepPlaying = false;
                            }
                        }
                    }
                }
            }
        }
    }
}

int main()
{
    srand((unsigned int)time(NULL));

    // Init board with empty boxes
    GameBoard board = {
        .values = {{' ', ' ', ' '}, {' ', ' ', ' '}, {' ', ' ', ' '}},
        .coords = {
            {{BOARD_START_Y + 1, 1}, {BOARD_START_Y + 1, 14}, {BOARD_START_Y + 1, 27}},
            {{BOARD_START_Y + 6, 1}, {BOARD_START_Y + 6, 14}, {BOARD_START_Y + 6, 27}},
            {{BOARD_START_Y + 11, 1}, {BOARD_START_Y + 11, 14}, {BOARD_START_Y + 11, 27}}}};

    Button controls[2] = {
        {"Yes", CONTROLS_START_Y + 3, 5},
        {"No", CONTROLS_START_Y + 3, 19}};

    // Init ncurses
    initscr();
    cbreak();
    noecho();
    curs_set(0);
    keypad(stdscr, TRUE);

    // Enable mouse
    mousemask(ALL_MOUSE_EVENTS, NULL);
    mouseinterval(0);

    // Enable terminal colours if possible
    if (has_colors())
    {
        start_color();
        init_pair(PAIR_PLAYER, COLOR_GREEN, COLOR_BLACK);
        init_pair(PAIR_CPU, COLOR_RED, COLOR_BLACK);
        init_pair(PAIR_ACCENT, COLOR_YELLOW, COLOR_BLACK);
        init_pair(PAIR_HEADER, COLOR_CYAN, COLOR_BLACK);
        init_pair(PAIR_BUTTON, COLOR_WHITE, COLOR_BLACK);
    }

    play(board, controls);

    endwin();
    return 0;
}