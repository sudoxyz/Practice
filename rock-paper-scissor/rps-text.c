#include <stdio.h>
#include <stdbool.h>
#include <stdlib.h>
#include <time.h>

typedef struct
{
    int win;
    int loss;
    int draw;
    int money;
} GameStats;

GameStats stats = {
    .win = 0,
    .loss = 0,
    .draw = 0,
    .money = 1000};

void clearTerm()
{
    printf("\033[1;1H\033[2J");
}

int decideWin(char player, char computer)
{
    // Draw
    if (player == computer)
    {
        return -1;
    }
    // Player rock & Computer paper (Lose)
    else if (player == 'r' && computer == 'p')
    {
        return 0;
    }
    // Player rock & Computer scissor (Win)
    else if (player == 'r' && computer == 's')
    {
        return 1;
    }
    // Player paper & Computer rock (Win)
    else if (player == 'p' && computer == 'r')
    {
        return 1;
    }
    // Player paper & Computer scissor (Lose)
    else if (player == 'p' && computer == 's')
    {
        return 0;
    }
    // Player scissor & Computer rock (Lose)
    else if (player == 's' && computer == 'r')
    {
        return 0;
    }
    // Player scissor & Computer paper (Win)
    else if (player == 's' && computer == 'p')
    {
        return 1;
    }
}

char computerTurn()
{
    srand(time(NULL));
    char choices[] = {'r', 'p', 's'};
    int randNum = rand() % 3;

    char turn = choices[randNum];

    return turn;
}

void printStats()
{
    clearTerm();
    printf("\nWins: %d | Losses: %d | Draws: %d | Money: £%d\n", stats.win, stats.loss, stats.draw, stats.money);
}

int getBet()
{
    int bet;
    bool valid = false;

    while (!valid)
    {
        clearTerm();
        printStats();
        printf("Balance: £%d - Please enter your bet: £", stats.money);
        scanf("%d", &bet);
        if (bet <= 0)
        {
            printf("Your bet is invalid. Please enter a bet greater than £0");
        }
        else if (bet > stats.money)
        {
            printf("\nYou have an insufficient balance (£%d) to make your bet (£%d)", stats.money, bet);
        }
        else
        {
            valid = true;
        }
    }

    stats.money -= bet;
    return bet;
}

void main()
{
    bool playing = true;

    while (playing)
    {
        char player;
        char computer;
        int win;
        int bet = getBet();

        bool valid = false;

        while (!valid)
        {
            printf("\nRock, Paper, or Scissors? (r/p/s): ");
            scanf(" %c", &player);

            if (player == 'r' || player == 'p' || player == 's')
            {
                valid = true;
            }
            else
            {
                printf("Invalid move.\n");
            }
        }

        if (valid)
        {
            computer = computerTurn();
            // computer = 'r';
            win = decideWin(player, computer);

            if (win == -1)
            {
                printf("\nDraw!! (+£%d)\n", bet);
                stats.draw++;
                stats.money += bet;
            }
            else if (win == 0)
            {
                printf("\nYou lose... (-£%d)\n", bet);
                stats.loss++;
            }
            else if (win == 1)
            {
                printf("\nYou win!! (+£%d)\n", bet);
                stats.win++;
                stats.money += bet * 2;
            }
        }

        char yn;
        printf("\nPlay again? (y/n): ");
        scanf(" %c", &yn);
        if (yn == 'n')
        {
            playing = false;
        }
        else
        {
            playing = true;
        }
    }
}