import json
import math
import os

SAVE_FILE = "blackjack_save.json"
MAX_LOAN_DEBT = 5000
INTEREST_RATE = 0.10


class PlayerAccount:
    """Manages persistent bankroll, loan debt, and win/loss/push records."""

    def __init__(self) -> None:
        self.bankroll = 1000
        self.loan_debt = 0
        self.wins = 0
        self.losses = 0
        self.pushes = 0
        self.resets = 0
        self.loaded_from_disk = self.load()

    def load(self) -> bool:
        if not os.path.exists(SAVE_FILE):
            return False
        try:
            with open(SAVE_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
            self.bankroll = max(0, int(data.get("bankroll", 1000)))
            self.loan_debt = max(0, int(data.get("loan_debt", 0)))
            self.wins = max(0, int(data.get("wins", 0)))
            self.losses = max(0, int(data.get("losses", 0)))
            self.pushes = max(0, int(data.get("pushes", 0)))
            self.resets = max(0, int(data.get("resets", 0)))
            return True
        except (OSError, ValueError, TypeError):
            return False

    def save(self) -> None:
        data = {
            "bankroll": self.bankroll,
            "loan_debt": self.loan_debt,
            "wins": self.wins,
            "losses": self.losses,
            "pushes": self.pushes,
            "resets": self.resets
        }
        try:
            with open(SAVE_FILE, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2)
        except OSError:
            pass

    def apply_round_interest(self) -> int:
        if self.loan_debt <= 0:
            return 0
        interest = max(1, math.ceil(self.loan_debt * INTEREST_RATE))
        self.loan_debt += interest
        return interest

    def reset_bankruptcy(self) -> None:
        self.bankroll = 1000
        self.losses = 0
        self.wins = 0
        self.pushes = 0
        self.resets += 1
        self.loan_debt = 0
        self.save()
