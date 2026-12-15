def initDeck(num_decks=6):
    suits = ["S", "C", "D", "H"]
    # 2-10 = number cards, 11 = J, 12 = Q, 13 = K, 14 = A
    ranks = [2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14]
    return [[r, s] for _ in range(num_decks) for s in suits for r in ranks]


def parseRoyal(rank_str):
    royals = {"J": 11, "Q": 12, "K": 13, "A": 14}
    if rank_str in royals:
        return royals[rank_str]
    return int(rank_str)


def getHiLoValue(rank):
    if 2 <= rank <= 6:
        return 1
    elif 7 <= rank <= 9:
        return 0
    else:  # 10, J (11), Q (12), K (13), A (14)
        return -1


def getAdvantageAdvice(true_count):
    if true_count >= 4:
        return "Strong Player Advantage — Max Bet"
    elif true_count >= 2:
        return "Player Advantage — Increase Bet"
    elif true_count <= -2:
        return "House Advantage — Minimum Bet / Sit Out"
    else:
        return "Neutral — Base Bet"


def trackCards(deck):
    running_count = 0

    while len(deck) > 0:
        raw = input("\nEnter shown card (e.g., 9H, AS, 10D) or press Enter to quit: ").strip().upper()
        
        if not raw:
            break

        if len(raw) < 2:
            print("Invalid format. E.g., 9H or AS")
            continue

        rank_part, suit_part = raw[:-1], raw[-1]

        try:
            rank = parseRoyal(rank_part)
        except ValueError:
            print("Invalid rank. Use 2-10, J, Q, K, or A.")
            continue

        card = [rank, suit_part]

        if card in deck:
            deck.remove(card)
            
            # Update counts
            running_count += getHiLoValue(rank)
            decks_remaining = max(len(deck) / 52, 0.5)  # Prevent division by zero near end of shoe
            true_count = running_count / decks_remaining

            print(f"Removed: {raw} ({getHiLoValue(rank):+d})")
            print(f"Running Count: {running_count:+d} | Decks Left: {decks_remaining:.1f} | True Count: {true_count:+.2f}")
            print(f"Status: {getAdvantageAdvice(true_count)}")
        else:
            print("Card not in remaining shoe or invalid suit (S, C, D, H).")

    return deck


def main():
    try:
        num_decks = int(input("Enter number of decks in shoe (default 6): ") or 6)
    except ValueError:
        num_decks = 6

    deck = initDeck(num_decks)
    print(f"Initialized {num_decks}-deck shoe ({len(deck)} cards).")
    trackCards(deck)


if __name__ == "__main__":
    main()