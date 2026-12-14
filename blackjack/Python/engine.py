import random

SUITS = ["♠", "♥", "♦", "♣"]
RANKS = ["A", "2", "3", "4", "5", "6", "7", "8", "9", "10", "J", "Q", "K"]
MAX_HANDS = 4

Card = tuple[str, str]


def create_deck() -> list[Card]:
    """Return a shuffled 52-card deck."""
    deck = [(rank, suit) for suit in SUITS for rank in RANKS]
    random.shuffle(deck)
    return deck


def card_value(rank: str) -> int:
    """Return the base point value of a rank for split eligibility."""
    if rank in ("J", "Q", "K"):
        return 10
    if rank == "A":
        return 11
    return int(rank)


def calculate_hand(hand: list[Card]) -> int:
    """Calculate the best Blackjack score for a hand, adjusting Aces from 11 to 1 as needed."""
    total = 0
    aces = 0
    for rank, _ in hand:
        if rank in ("J", "Q", "K"):
            total += 10
        elif rank == "A":
            total += 11
            aces += 1
        else:
            total += int(rank)

    while total > 21 and aces > 0:
        total -= 10
        aces -= 1
    return total


def is_splittable(cards: list[Card], total_hands: int, bankroll: int, bet: int, is_split_ace: bool) -> bool:
    """Check whether a hand is eligible to split."""
    if total_hands >= MAX_HANDS or is_split_ace:
        return False
    if len(cards) != 2 or bankroll < bet:
        return False
    r1, r2 = cards[0][0], cards[1][0]
    return r1 == r2 or card_value(r1) == card_value(r2)


def format_cards(hand: list[Card], hide_hole_card: bool = False) -> str:
    """Render cards side-by-side as ASCII art."""
    if not hand:
        return "\n\n\n\n"

    lines = ["", "", "", "", ""]
    for idx, (rank, suit) in enumerate(hand):
        if hide_hole_card and idx == 1:
            lines[0] += "┌─────┐ "
            lines[1] += "│░░░░░│ "
            lines[2] += "│░░░░░│ "
            lines[3] += "│░░░░░│ "
            lines[4] += "└─────┘ "
        else:
            top_rank = f"{rank:<2}"
            bot_rank = f"{rank:>2}"
            lines[0] += "┌─────┐ "
            lines[1] += f"│{top_rank}   │ "
            lines[2] += f"│  {suit}  │ "
            lines[3] += f"│   {bot_rank}│ "
            lines[4] += "└─────┘ "

    return "\n".join(lines)
