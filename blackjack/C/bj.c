#include <stdio.h>
#include <stdlib.h>
#include <time.h>
#include <stdbool.h>
#include <string.h>

#define MAX_HAND_SIZE 12
#define DECK_SIZE 52
#define MIN_BET 10.0
#define RESHUFFLE_THRESHOLD 37

typedef struct
{
    double money;
    double moneyWon;
    double highScore;
    int wins;
    int losses;
    int pushes;
    int blackjacks;
    int rounds;
} GameStats;

GameStats stats = {
    .money = 1000.0,
    .moneyWon = 0.0,
    .highScore = 0.0,
    .wins = 0,
    .losses = 0,
    .pushes = 0,
    .blackjacks = 0,
    .rounds = 0};

typedef enum
{
    SUIT_SPADES = 0,
    SUIT_HEARTS,
    SUIT_DIAMONDS,
    SUIT_CLUBS
} Suit;

typedef struct
{
    int rank; // 1 (Ace) to 13 (King)
    Suit suit;
} Card;

typedef struct
{
    Card cards[MAX_HAND_SIZE];
    double bet;
    int count;
} Hand;

const char *SUITS[] = {"♠", "♥", "♦", "♣"};
const char *RANKS[] = {"", "A", "2", "3", "4", "5", "6", "7", "8", "9", "10", "J", "Q", "K"};

// Initialise and shuffle the deck
void createDeck(Card deck[])
{
    int index = 0;

    for (int suit = 0; suit < 4; suit++)
    {
        for (int rank = 1; rank <= 13; rank++)
        {
            deck[index].rank = rank;
            deck[index].suit = (Suit)suit;
            index++;
        }
    }

    // Shuffle Deck
    for (int i = DECK_SIZE - 1; i > 0; i--)
    {
        int j = rand() % (i + 1);
        Card temp = deck[j];
        deck[j] = deck[i];
        deck[i] = temp;
    }
}

// Clear terminal using standard ANSI escape sequence
void clearScreen(void)
{
    printf("\033[1;1H\033[2J");
}

// Safely read a single character and flush the remaining input line
char getCharInput(void)
{
    char c;
    if (scanf(" %c", &c) != 1)
    {
        return '\0';
    }
    int ch;
    while ((ch = getchar()) != '\n' && ch != EOF)
        ;
    return c;
}

// Get given card value
int cardValue(int rank)
{
    if (rank >= 10)
    {
        return 10;
    }
    else if (rank == 1)
    {
        return 11;
    }
    else
    {
        return rank;
    }
}

// Calculate hand value with soft Ace handling
int calcHand(const Hand *hand)
{
    int total = 0;
    int aces = 0;

    for (int idx = 0; idx < hand->count; idx++)
    {
        int value = cardValue(hand->cards[idx].rank);
        total += value;
        if (value == 11)
        {
            aces++;
        }
    }

    while (total > 21 && aces > 0)
    {
        total -= 10;
        aces--;
    }

    return total;
}

// Print ASCII cards side-by-side
void printCards(const Hand *hand, bool hideSecondCard)
{
    if (hand->count == 0)
    {
        printf("\n\n\n\n\n");
        return;
    }

    char lines[5][512] = {"", "", "", "", ""};
    char buf[64];

    for (int idx = 0; idx < hand->count; idx++)
    {
        if (hideSecondCard && idx == 1)
        {
            strcat(lines[0], "┌─────┐ ");
            strcat(lines[1], "│░░░░░│ ");
            strcat(lines[2], "│░░░░░│ ");
            strcat(lines[3], "│░░░░░│ ");
            strcat(lines[4], "└─────┘ ");
        }
        else
        {
            const char *rankStr = RANKS[hand->cards[idx].rank];
            const char *suitStr = SUITS[hand->cards[idx].suit];

            strcat(lines[0], "┌─────┐ ");

            snprintf(buf, sizeof(buf), "│%-2s   │ ", rankStr);
            strcat(lines[1], buf);

            snprintf(buf, sizeof(buf), "│  %s  │ ", suitStr);
            strcat(lines[2], buf);

            snprintf(buf, sizeof(buf), "│   %2s│ ", rankStr);
            strcat(lines[3], buf);

            strcat(lines[4], "└─────┘ ");
        }
    }

    for (int row = 0; row < 5; row++)
    {
        printf("%s\n", lines[row]);
    }
}

// Draw a card from the top of the deck
Card drawCard(const Card deck[], int *deckTop)
{
    return deck[(*deckTop)++];
}

// Print the current dealer and player hands
void printHands(const Hand *dealerHand, const Hand *playerHand, bool hideDealerCard)
{
    clearScreen();
    if (hideDealerCard)
    {
        printf("\nDealer's Hand: %d\n", cardValue(dealerHand->cards[0].rank));
        printCards(dealerHand, true);
    }
    else
    {
        printf("\nDealer's Hand: %d\n", calcHand(dealerHand));
        printCards(dealerHand, false);
    }

    printf("Your Hand: %d\n", calcHand(playerHand));
    printCards(playerHand, false);
}

// Dealer draws until reaching at least 17
void playDealerTurn(Hand *dealerHand, const Hand *playerHand, const Card deck[], int *deckTop)
{
    printHands(dealerHand, playerHand, false);
    while (calcHand(dealerHand) < 17)
    {
        dealerHand->cards[dealerHand->count++] = drawCard(deck, deckTop);
        printHands(dealerHand, playerHand, false);
    }
}

// Take bet and deal initial two cards to player and dealer
void startDeal(Hand *playerHand, Hand *dealerHand, const Card deck[], int *deckTop)
{
    static double lastBet = 0.0; // Retains its value between rounds
    bool validBet = false;
    double bet = 0.0;
    char input[64];

    while (!validBet)
    {
        printf("You have £%.2f to bet.\n", stats.money);

        if (lastBet > 0.0)
        {
            if (lastBet > stats.money)
            {
                lastBet = stats.money;
            }
            printf("Please enter your bet (min £%.2f, or press Enter for £%.2f): ", MIN_BET, lastBet);
        }
        else
        {
            printf("Please enter your bet (min £%.2f): ", MIN_BET);
        }

        if (fgets(input, sizeof(input), stdin) == NULL)
        {
            continue;
        }

        // If user just pressed Enter and a previous bet exists
        if (input[0] == '\n')
        {
            if (lastBet > 0.0)
            {
                bet = lastBet;
            }
            else
            {
                printf("No previous bet available. Please enter a number.\n\n");
                continue;
            }
        }
        else if (sscanf(input, "%lf", &bet) != 1)
        {
            printf("Please enter a valid number.\n\n");
            continue;
        }

        if (bet > stats.money)
        {
            printf("Insufficient balance (£%.2f) to bet £%.2f.\n\n", stats.money, bet);
        }
        else if (bet < MIN_BET)
        {
            printf("£%.2f is less than the minimum bet (£%.2f).\n\n", bet, MIN_BET);
        }
        else
        {
            validBet = true;
        }
    }

    lastBet = bet; // Save this bet for the next round
    stats.money -= bet;

    *playerHand = (Hand){.bet = bet, .count = 0};
    *dealerHand = (Hand){.bet = 0.0, .count = 0};

    playerHand->cards[playerHand->count++] = drawCard(deck, deckTop);
    dealerHand->cards[dealerHand->count++] = drawCard(deck, deckTop);
    playerHand->cards[playerHand->count++] = drawCard(deck, deckTop);
    dealerHand->cards[dealerHand->count++] = drawCard(deck, deckTop);
}

void printStats(void)
{
    printf("%d Wins / %d Losses / %d Pushes / %d Blackjacks / %d Rounds / £%.2f Won / £%.2f High Score\n\n",
           stats.wins, stats.losses, stats.pushes, stats.blackjacks, stats.rounds, stats.moneyWon, stats.highScore);
}

void saveStats(const GameStats *s)
{
    FILE *fp = fopen("stats.txt", "w");
    if (fp == NULL)
    {
        perror("Failed to save stats");
        return;
    }

    fprintf(fp, "money: %.2f\n", s->money);
    fprintf(fp, "moneyWon: %.2f\n", s->moneyWon);
    fprintf(fp, "highScore: %.2f\n", s->highScore);
    fprintf(fp, "wins: %d\n", s->wins);
    fprintf(fp, "losses: %d\n", s->losses);
    fprintf(fp, "pushes: %d\n", s->pushes);
    fprintf(fp, "blackjacks: %d\n", s->blackjacks);
    fprintf(fp, "rounds: %d\n", s->rounds);

    fclose(fp);
}

void loadStats(GameStats *s)
{
    FILE *fp = fopen("stats.txt", "r");
    if (fp == NULL)
    {
        // First time playing: keep default values
        return;
    }

    // Read each line matching the exact format written in saveStats
    fscanf(fp, "money: %lf\n", &s->money);
    fscanf(fp, "moneyWon: %lf\n", &s->moneyWon);
    fscanf(fp, "highScore: %lf\n", &s->highScore);
    fscanf(fp, "wins: %d\n", &s->wins);
    fscanf(fp, "losses: %d\n", &s->losses);
    fscanf(fp, "pushes: %d\n", &s->pushes);
    fscanf(fp, "blackjacks: %d\n", &s->blackjacks);
    fscanf(fp, "rounds: %d\n", &s->rounds);

    fclose(fp);

    // Give a fresh bankroll if they went bankrupt last session
    if (s->money < MIN_BET)
    {
        printf("Previous bankroll was below £%.2f. Resetting stats and balance to £1000.00!\n", MIN_BET);
        s->money = 1000.0;
        s->blackjacks = 0;
        s->losses = 0;
        s->moneyWon = 0.0;
        s->pushes = 0;
        s->rounds = 0;
        s->wins = 0;
    }
}

int main(void)
{
    loadStats(&stats);

    srand((unsigned int)time(NULL));

    Card deck[DECK_SIZE];
    int deckTop = 0;
    createDeck(deck);

    Hand playerHand = {0};
    Hand dealerHand = {0};

    printf("Welcome to C-based Blackjack!\n\n");

    bool keepPlaying = true;

    while (keepPlaying && stats.money >= MIN_BET)
    {
        if (deckTop > RESHUFFLE_THRESHOLD)
        {
            createDeck(deck);
            deckTop = 0;
        }

        clearScreen();
        printStats();

        startDeal(&playerHand, &dealerHand, deck, &deckTop);
        printHands(&dealerHand, &playerHand, true);

        int playerScore = calcHand(&playerHand);
        int dealerScore = calcHand(&dealerHand);

        // Check for natural Blackjack on initial two cards
        if (playerScore == 21 || dealerScore == 21)
        {
            printHands(&dealerHand, &playerHand, false);
            if (playerScore == 21 && dealerScore == 21)
            {
                stats.money += playerHand.bet;
                printf("Both you and the dealer have Blackjack! Push.\n");
                stats.pushes++;
            }
            else if (playerScore == 21)
            {
                double winnings = playerHand.bet * 1.5;
                stats.money += playerHand.bet + winnings;
                stats.moneyWon += winnings;
                printf("Blackjack!! Payout is 3:2. You win £%.2f!\n", winnings);
                stats.blackjacks++;
            }
            else
            {
                printf("Dealer has Blackjack. You lose £%.2f.\n", playerHand.bet);
                stats.losses++;
            }
        }
        else
        {
            // Player action loop
            bool playerTurn = true;
            bool playerBusted = false;
            while (playerTurn)
            {
                bool canDouble = (playerHand.count == 2 && stats.money >= playerHand.bet);
                char move = '\0';
                while (true)
                {
                    if (canDouble)
                    {
                        printf("Hit, Stand, or Double? (h/s/d): ");
                    }
                    else
                    {
                        printf("Hit or Stand? (h/s): ");
                    }
                    move = getCharInput();
                    if (move == 'h' || move == 's' || (move == 'd' && canDouble))
                    {
                        break;
                    }
                    printf("Enter a valid move.\n");
                }
                if (move == 'h')
                {
                    playerHand.cards[playerHand.count++] = drawCard(deck, &deckTop);
                    printHands(&dealerHand, &playerHand, true);
                    if (calcHand(&playerHand) > 21)
                    {
                        printHands(&dealerHand, &playerHand, false);
                        printf("Bust! You lose £%.2f.\n", playerHand.bet);
                        stats.losses++;
                        playerBusted = true;
                        playerTurn = false;
                    }
                }
                else if (move == 's')
                {
                    playerTurn = false;
                }
                else if (move == 'd')
                {
                    stats.money -= playerHand.bet;
                    playerHand.bet *= 2.0;
                    playerHand.cards[playerHand.count++] = drawCard(deck, &deckTop);
                    if (calcHand(&playerHand) > 21)
                    {
                        printHands(&dealerHand, &playerHand, false);
                        printf("Bust! You lose £%.2f.\n", playerHand.bet);
                        stats.losses++;
                        playerBusted = true;
                    }
                    playerTurn = false;
                }
            }
            // Dealer turn & final outcome resolution
            if (!playerBusted)
            {
                playDealerTurn(&dealerHand, &playerHand, deck, &deckTop);
                playerScore = calcHand(&playerHand);
                dealerScore = calcHand(&dealerHand);
                if (dealerScore > 21)
                {
                    stats.money += playerHand.bet * 2.0;
                    stats.moneyWon += playerHand.bet;
                    printf("Dealer bust! You win £%.2f!\n", playerHand.bet);
                    stats.wins++;
                }
                else if (playerScore > dealerScore)
                {
                    stats.money += playerHand.bet * 2.0;
                    stats.moneyWon += playerHand.bet;
                    printf("You win £%.2f!\n", playerHand.bet);
                    stats.wins++;
                }
                else if (playerScore == dealerScore)
                {
                    stats.money += playerHand.bet;
                    printf("Push.\n");
                    stats.pushes++;
                }
                else
                {
                    printf("You lose £%.2f.\n", playerHand.bet);
                    stats.losses++;
                }
            }
        }
        stats.rounds++;
        // Update high score live if current moneyWon beats the record
        if (stats.moneyWon > stats.highScore)
        {
            stats.highScore = stats.moneyWon;
        }
        // Save progress after every round
        saveStats(&stats);
        // Check for bankruptcy before asking to continue
        if (stats.money < MIN_BET)
        {
            printf("\nYou're out of funds (Balance: £%.2f). Game over!\n", stats.money);
            break;
        }
        printf("\nBalance: £%.2f | Would you like to play again? (y/n): ", stats.money);
        char yn = getCharInput();
        if (yn != 'y' && yn != 'Y')
        {
            keepPlaying = false;
        }
        printf("\n");
    }
    if (stats.money >= MIN_BET)
    {
        printf("Thanks for playing! Final balance: £%.2f\n\nGame Stats:\n", stats.money);
    }
    else
    {
        printf("Thanks for playing!\n\nGame Stats:\n");
    }
    printStats();
    saveStats(&stats);
    return 0;
}