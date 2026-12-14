#include <ncurses.h>
#include <stdbool.h>
#include <stdlib.h>
#include <time.h>

typedef struct {
    int win;
    int loss;
    int draw;
    int money;
} GameStats;

typedef struct {
    int x, y, w, h;
    const char *label;
    char value;
} Button;

GameStats stats = {
    .win = 0,
    .loss = 0,
    .draw = 0,
    .money = 1000
};

int decideWin(char player, char computer) {
    if (player == computer) return -1;
    if ((player == 'r' && computer == 's') ||
        (player == 'p' && computer == 'r') ||
        (player == 's' && computer == 'p')) {
        return 1;
    }
    return 0;
}

char computerTurn(void) {
    char choices[] = {'r', 'p', 's'};
    return choices[rand() % 3];
}

const char *moveName(char m) {
    switch (m) {
        case 'r': return "Rock";
        case 'p': return "Paper";
        case 's': return "Scissors";
        default:  return "";
    }
}

void drawButton(Button b, bool active) {
    if (active) attron(A_REVERSE);
    mvprintw(b.y, b.x, "+------------+");
    mvprintw(b.y + 1, b.x, "| %-10s |", b.label);
    mvprintw(b.y + 2, b.x, "+------------+");
    if (active) attroff(A_REVERSE);
}

bool isClicked(Button b, int mx, int my) {
    return (mx >= b.x && mx < b.x + b.w &&
            my >= b.y && my < b.y + b.h);
}

void drawHeader(void) {
    attron(A_BOLD);
    mvprintw(1, 2, "Wins: %d | Losses: %d | Draws: %d | Money: £%d",
             stats.win, stats.loss, stats.draw, stats.money);
    attroff(A_BOLD);
    mvhline(2, 2, ACS_HLINE, 52);
}

int getBet(void) {
    int bet = 0;
    char input[32];
    char errorMsg[64] = "";

    while (true) {
        clear();
        drawHeader();

        if (errorMsg[0] != '\0') {
            attron(COLOR_PAIR(2));
            mvprintw(6, 2, "%s", errorMsg);
            attroff(COLOR_PAIR(2));
        }

        mvprintw(4, 2, "Balance: £%d - Enter your bet: £", stats.money);
        echo();
        curs_set(1);
        refresh();

        getnstr(input, sizeof(input) - 1);

        noecho();
        curs_set(0);

        bet = atoi(input);
        if (bet <= 0) {
            snprintf(errorMsg, sizeof(errorMsg), "Invalid bet. Please enter more than £0.");
        } else if (bet > stats.money) {
            snprintf(errorMsg, sizeof(errorMsg), "Insufficient balance (£%d) for a £%d bet.", stats.money, bet);
        } else {
            stats.money -= bet;
            return bet;
        }
    }
}

char getPlayerMove(int bet) {
    Button btns[3] = {
        {2,  7, 14, 3, "  [R]ock",     'r'},
        {18, 7, 14, 3, "  [P]aper",    'p'},
        {34, 7, 14, 3, " [S]cissors",  's'}
    };

    MEVENT event;

    while (true) {
        clear();
        drawHeader();
        mvprintw(4, 2, "Current Bet: £%d", bet);
        mvprintw(5, 2, "Click a button (or press r/p/s):");

        for (int i = 0; i < 3; i++) {
            drawButton(btns[i], false);
        }
        refresh();

        int ch = getch();
        if (ch == 'r' || ch == 'p' || ch == 's') {
            return (char)ch;
        } else if (ch == KEY_MOUSE) {
            if (getmouse(&event) == OK && (event.bstate & BUTTON1_CLICKED || event.bstate & BUTTON1_PRESSED)) {
                for (int i = 0; i < 3; i++) {
                    if (isClicked(btns[i], event.x, event.y)) {
                        drawButton(btns[i], true);
                        refresh();
                        napms(120); // Brief visual click feedback
                        return btns[i].value;
                    }
                }
            }
        }
    }
}

bool askPlayAgain(char player, char computer, int win, int bet) {
    Button yesBtn = {2,  11, 14, 3, "   [Y]es", 'y'};
    Button noBtn  = {18, 11, 14, 3, "   [N]o",  'n'};
    MEVENT event;

    while (true) {
        clear();
        drawHeader();

        mvprintw(4, 2, "You chose: %s  |  Computer chose: %s", moveName(player), moveName(computer));

        if (win == -1) {
            attron(COLOR_PAIR(3) | A_BOLD);
            mvprintw(6, 2, "Draw!! (+£%d)", bet);
            attroff(COLOR_PAIR(3) | A_BOLD);
        } else if (win == 0) {
            attron(COLOR_PAIR(2) | A_BOLD);
            mvprintw(6, 2, "You lose... (-£%d)", bet);
            attroff(COLOR_PAIR(2) | A_BOLD);
        } else {
            attron(COLOR_PAIR(1) | A_BOLD);
            mvprintw(6, 2, "You win!! (+£%d)", bet);
            attroff(COLOR_PAIR(1) | A_BOLD);
        }

        if (stats.money <= 0) {
            mvprintw(8, 2, "You are out of money! Press any key or click to exit.");
            refresh();
            getch();
            return false;
        }

        mvprintw(9, 2, "Play again?");
        drawButton(yesBtn, false);
        drawButton(noBtn, false);
        refresh();

        int ch = getch();
        if (ch == 'y' || ch == 'Y') return true;
        if (ch == 'n' || ch == 'N') return false;

        if (ch == KEY_MOUSE) {
            if (getmouse(&event) == OK && (event.bstate & BUTTON1_CLICKED || event.bstate & BUTTON1_PRESSED)) {
                if (isClicked(yesBtn, event.x, event.y)) {
                    drawButton(yesBtn, true);
                    refresh();
                    napms(120);
                    return true;
                }
                if (isClicked(noBtn, event.x, event.y)) {
                    drawButton(noBtn, true);
                    refresh();
                    napms(120);
                    return false;
                }
            }
        }
    }
}

int main(void) {
    srand((unsigned int)time(NULL));

    // Initialize ncurses
    initscr();
    cbreak();
    noecho();
    keypad(stdscr, TRUE);
    curs_set(0);

    // Enable mouse events
    mousemask(ALL_MOUSE_EVENTS, NULL);
    mouseinterval(0); // Makes clicks register immediately without waiting for double-click

    // Setup colors if terminal supports them
    if (has_colors()) {
        start_color();
        init_pair(1, COLOR_GREEN, COLOR_BLACK);
        init_pair(2, COLOR_RED, COLOR_BLACK);
        init_pair(3, COLOR_YELLOW, COLOR_BLACK);
    }

    bool playing = true;
    while (playing && stats.money > 0) {
        int bet = getBet();
        char player = getPlayerMove(bet);
        char computer = computerTurn();
        int win = decideWin(player, computer);

        if (win == -1) {
            stats.draw++;
            stats.money += bet;
        } else if (win == 0) {
            stats.loss++;
        } else {
            stats.win++;
            stats.money += bet * 2;
        }

        playing = askPlayAgain(player, computer, win, bet);
    }

    endwin(); // Restore normal terminal behavior
    return 0;
}