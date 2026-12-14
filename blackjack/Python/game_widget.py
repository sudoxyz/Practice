import asyncio
from textual import work
from textual.app import ComposeResult
from textual.containers import Grid, Horizontal, Vertical
from textual.widgets import Button, Input, Static

from engine import (
    MAX_HANDS,
    Card,
    calculate_hand,
    create_deck,
    format_cards,
    is_splittable,
)
from storage import INTEREST_RATE, MAX_LOAN_DEBT, SAVE_FILE, PlayerAccount


class BlackjackGame(Vertical):
    """Blackjack table widget with animations, multi-splitting, doubling, loans, and persistence."""

    DEAL_DELAY = 0.40
    DEALER_DRAW_DELAY = 0.70

    def __init__(self) -> None:
        super().__init__()
        self.account = PlayerAccount()
        self.deck: list[Card] = []
        self.player_hands: list[dict] = []
        self.active_hand_idx = 0
        self.dealer_hand: list[Card] = []
        self.round_active = False
        self.animating = False

    def compose(self) -> ComposeResult:
        yield Static("", id="scoreboard", markup=False)

        with Horizontal(id="betting_row"):
            yield Input(
                placeholder="Enter wager ($)",
                id="bet_input",
                type="integer",
                value="50",
            )
            yield Button("+$10", id="add_10_btn")
            yield Button("+$50", id="add_50_btn")
            yield Button("+$100", id="add_100_btn")
            yield Button("All In", id="all_in_btn")
            yield Button("Deal [D]", id="deal_btn", variant="success")

        with Horizontal(id="loan_row"):
            yield Button("Borrow $500", id="borrow_500_btn", variant="primary")
            yield Button("Borrow $1,000", id="borrow_1000_btn", variant="primary")
            yield Button("Pay $250", id="pay_250_btn", variant="warning", disabled=True)
            yield Button("Pay Full Loan", id="pay_all_btn", variant="warning", disabled=True)
            yield Button("Fresh Reset ($1k)", id="reset_btn", variant="error", disabled=True)

        with Vertical(id="dealer_box", classes="hand-box"):
            yield Static("Dealer's Hand", id="dealer_label", classes="section-title", markup=False)
            yield Static("\n\n\n\n", id="dealer_cards", classes="cards-display", markup=False)

        with Grid(id="player_hands_grid"):
            for idx in range(MAX_HANDS):
                hidden_cls = "" if idx == 0 else "hidden"
                with Vertical(id=f"hand_{idx}_box", classes=f"hand-box player-hand {hidden_cls}"):
                    yield Static(
                        "Your Hand" if idx == 0 else f"Split Hand {idx + 1}",
                        id=f"hand_{idx}_label",
                        classes="section-title",
                        markup=False,
                    )
                    yield Static("\n\n\n\n", id=f"hand_{idx}_cards", classes="cards-display", markup=False)

        with Horizontal(id="controls"):
            yield Button("Hit [H]", id="hit_btn", variant="primary", disabled=True)
            yield Button("Stand [S]", id="stand_btn", variant="warning", disabled=True)
            yield Button("Double Down [R]", id="double_btn", variant="default", disabled=True)
            yield Button("Split [P]", id="split_btn", variant="default", disabled=True)

        # markup=False prevents Rich from parsing square brackets like [Loan interest: ...] as tags
        yield Static("", id="status", markup=False)

    def on_mount(self) -> None:
        self.update_scoreboard()
        self.set_betting_phase()
        self.clamp_bet_input()

        if self.account.loaded_from_disk:
            self.update_status(
                f"Loaded saved game from {SAVE_FILE}! Place your bet and press Deal."
            )
        else:
            self.account.save()
            self.update_status("Place your bet above and click 'Deal' (or press D)!")

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if self.animating:
            return

        btn_id = event.button.id
        if btn_id == "add_10_btn":
            self.adjust_bet_input(10)
        elif btn_id == "add_50_btn":
            self.adjust_bet_input(50)
        elif btn_id == "add_100_btn":
            self.adjust_bet_input(100)
        elif btn_id == "all_in_btn":
            self.query_one("#bet_input", Input).value = str(self.account.bankroll)
        elif btn_id == "deal_btn":
            self.start_deal()
        elif btn_id == "borrow_500_btn":
            self.take_loan(500)
        elif btn_id == "borrow_1000_btn":
            self.take_loan(1000)
        elif btn_id == "pay_250_btn":
            self.repay_loan(250)
        elif btn_id == "pay_all_btn":
            self.repay_loan(self.account.loan_debt)
        elif btn_id == "reset_btn":
            self.fresh_reset()
        elif btn_id == "hit_btn":
            self.hit()
        elif btn_id == "stand_btn":
            self.stand()
        elif btn_id == "double_btn":
            self.double_down()
        elif btn_id == "split_btn":
            self.split_hand()

    def on_input_submitted(self, event: Input.Submitted) -> None:
        if event.input.id == "bet_input" and not self.round_active and not self.animating:
            self.start_deal()

    def adjust_bet_input(self, amount: int) -> None:
        bet_input = self.query_one("#bet_input", Input)
        try:
            current = int(bet_input.value) if bet_input.value else 0
        except ValueError:
            current = 0
        new_val = min(self.account.bankroll, max(0, current + amount))
        bet_input.value = str(new_val)

    def clamp_bet_input(self) -> None:
        bet_input = self.query_one("#bet_input", Input)
        bankroll = self.account.bankroll
        try:
            prev_bet = int(bet_input.value)
            if bankroll == 0:
                bet_input.value = "0"
            elif prev_bet > bankroll:
                bet_input.value = str(bankroll)
            elif prev_bet <= 0 and bankroll > 0:
                bet_input.value = str(min(50, bankroll))
        except ValueError:
            bet_input.value = str(min(50, bankroll)) if bankroll > 0 else "0"

    def clear_outcome_highlights(self) -> None:
        for idx in range(MAX_HANDS):
            self.query_one(f"#hand_{idx}_box").remove_class("win-flash", "loss-flash", "push-flash")

    def take_loan(self, amount: int) -> None:
        if self.round_active or self.animating:
            return
        if self.account.loan_debt + amount > MAX_LOAN_DEBT:
            remaining = MAX_LOAN_DEBT - self.account.loan_debt
            self.update_status(
                f"Credit limit reached! Max loan debt is ${MAX_LOAN_DEBT:,} "
                f"(${remaining:,} credit remaining)."
            )
            return

        self.account.bankroll += amount
        self.account.loan_debt += amount
        self.account.save()
        self.update_scoreboard()
        self.set_betting_phase()
        self.clamp_bet_input()
        self.update_status(
            f"Borrowed ${amount:,}! Total debt: ${self.account.loan_debt:,} "
            f"(+{int(INTEREST_RATE * 100)}% interest accrues after every round)."
        )

    def repay_loan(self, amount: int) -> None:
        if self.round_active or self.animating or self.account.loan_debt <= 0:
            return

        payment = min(amount, self.account.loan_debt, self.account.bankroll)
        if payment <= 0:
            self.update_status("Insufficient bankroll to make a loan payment.")
            return

        self.account.bankroll -= payment
        self.account.loan_debt -= payment
        self.account.save()
        self.update_scoreboard()
        self.set_betting_phase()
        self.clamp_bet_input()

        if self.account.loan_debt == 0:
            self.update_status(f"Paid ${payment:,} — your loan is completely paid off!")
        else:
            self.update_status(
                f"Paid ${payment:,} toward your loan. Remaining debt: ${self.account.loan_debt:,}."
            )

    def fresh_reset(self) -> None:
        if self.round_active or self.animating:
            return
        self.account.reset_bankruptcy()
        self.query_one("#bet_input", Input).value = "50"
        self.clear_outcome_highlights()
        self.set_betting_phase()
        self.update_scoreboard()
        self.update_status("Bankruptcy declared — bankroll and debt reset to $1,000 / $0.")

    def start_deal(self) -> None:
        if self.round_active or self.animating:
            return

        if self.account.bankroll <= 0:
            self.update_status("You have $0! Take a loan above to keep playing.")
            return

        bet_input = self.query_one("#bet_input", Input)
        try:
            wager = int(bet_input.value)
        except ValueError:
            self.update_status("Invalid wager. Please enter a whole dollar amount.")
            return

        if wager < 1:
            self.update_status("Minimum bet is $1.")
            return
        if wager > self.account.bankroll:
            self.update_status(f"Insufficient funds! Your bankroll is ${self.account.bankroll:,}.")
            return

        self.account.bankroll -= wager
        self.round_active = True
        self.animating = True
        self.active_hand_idx = 0
        self.player_hands = [
            {"cards": [], "bet": wager, "doubled": False, "from_split": False, "split_ace": False}
        ]
        self.dealer_hand = []

        self.clear_outcome_highlights()
        for idx in range(1, MAX_HANDS):
            self.query_one(f"#hand_{idx}_box").add_class("hidden")

        self.update_scoreboard()
        self.lock_all_controls()

        if len(self.deck) < 25:
            self.deck = create_deck()

        self.animate_initial_deal()

    @work(exclusive=True)
    async def animate_initial_deal(self) -> None:
        self.refresh_table(hide_dealer=True)
        self.update_status("Dealing cards...")
        await asyncio.sleep(0.15)

        self.player_hands[0]["cards"].append(self.deck.pop())
        self.refresh_table(hide_dealer=True)
        await asyncio.sleep(self.DEAL_DELAY)

        self.dealer_hand.append(self.deck.pop())
        self.refresh_table(hide_dealer=True)
        await asyncio.sleep(self.DEAL_DELAY)

        self.player_hands[0]["cards"].append(self.deck.pop())
        self.refresh_table(hide_dealer=True)
        await asyncio.sleep(self.DEAL_DELAY)

        self.dealer_hand.append(self.deck.pop())
        self.refresh_table(hide_dealer=True)
        await asyncio.sleep(self.DEAL_DELAY)

        self.animating = False

        player_score = calculate_hand(self.player_hands[0]["cards"])
        dealer_score = calculate_hand(self.dealer_hand)

        if player_score == 21 or dealer_score == 21:
            self.refresh_table(hide_dealer=False)
            bet = self.player_hands[0]["bet"]
            if player_score == 21 and dealer_score == 21:
                self.account.pushes += 1
                self.account.bankroll += bet
                self.end_round(
                    f"Both got Blackjack! Push — ${bet:,} returned.",
                    outcomes=["push"],
                )
            elif player_score == 21:
                self.account.wins += 1
                profit = int(bet * 1.5)
                self.account.bankroll += bet + profit
                self.end_round(
                    f"Blackjack! Pays 3:2 — you won ${profit:,}!",
                    outcomes=["win"],
                )
            else:
                self.account.losses += 1
                self.end_round(
                    f"Dealer has Blackjack! You lost ${bet:,}.",
                    outcomes=["loss"],
                )
        else:
            self.update_action_buttons()
            self.update_status("Your turn: Hit, Stand, Double Down, or Split.")

    def current_hand(self) -> dict:
        return self.player_hands[self.active_hand_idx]

    def can_double_down(self) -> bool:
        if not self.round_active or self.animating:
            return False
        hand = self.current_hand()
        if hand.get("split_ace"):
            return False
        return len(hand["cards"]) == 2 and self.account.bankroll >= hand["bet"]

    def can_split(self) -> bool:
        if not self.round_active or self.animating:
            return False
        hand = self.current_hand()
        return is_splittable(
            cards=hand["cards"],
            total_hands=len(self.player_hands),
            bankroll=self.account.bankroll,
            bet=hand["bet"],
            is_split_ace=hand.get("split_ace", False),
        )

    def hit(self) -> None:
        if not self.round_active or self.animating:
            return

        hand = self.current_hand()
        hand["cards"].append(self.deck.pop())
        score = calculate_hand(hand["cards"])

        self.refresh_table(hide_dealer=True)

        if score >= 21:
            self.advance_hand_or_dealer(busted=(score > 21))
        else:
            self.update_action_buttons()
            hand_prefix = f"Hand {self.active_hand_idx + 1}: " if len(self.player_hands) > 1 else ""
            self.update_status(f"{hand_prefix}Total is {score}. Hit or Stand?")

    def stand(self) -> None:
        if not self.round_active or self.animating:
            return
        self.advance_hand_or_dealer(busted=False)

    def double_down(self) -> None:
        if not self.can_double_down():
            return

        hand = self.current_hand()
        extra_bet = hand["bet"]
        self.account.bankroll -= extra_bet
        hand["bet"] += extra_bet
        hand["doubled"] = True
        self.update_scoreboard()

        hand["cards"].append(self.deck.pop())
        score = calculate_hand(hand["cards"])
        self.refresh_table(hide_dealer=True)

        self.advance_hand_or_dealer(busted=(score > 21))

    def split_hand(self) -> None:
        if not self.can_split():
            return

        self.animating = True
        self.lock_all_controls()
        self.animate_split()

    @work(exclusive=True)
    async def animate_split(self) -> None:
        idx = self.active_hand_idx
        orig_hand = self.player_hands[idx]
        bet = orig_hand["bet"]
        self.account.bankroll -= bet

        card_a, card_b = orig_hand["cards"]
        splitting_aces = card_a[0] == "A"

        hand_left = {
            "cards": [card_a],
            "bet": bet,
            "doubled": False,
            "from_split": True,
            "split_ace": splitting_aces,
        }
        hand_right = {
            "cards": [card_b],
            "bet": bet,
            "doubled": False,
            "from_split": True,
            "split_ace": splitting_aces,
        }

        self.player_hands[idx : idx + 1] = [hand_left, hand_right]

        new_box_idx = len(self.player_hands) - 1
        self.query_one(f"#hand_{new_box_idx}_box").remove_class("hidden")

        self.update_scoreboard()
        self.refresh_table(hide_dealer=True)
        self.update_status(
            f"Splitting Hand {idx + 1} ({len(self.player_hands)}/{MAX_HANDS} hands active)..."
        )
        await asyncio.sleep(self.DEAL_DELAY)

        self.player_hands[idx]["cards"].append(self.deck.pop())
        self.refresh_table(hide_dealer=True)
        await asyncio.sleep(self.DEAL_DELAY)

        self.player_hands[idx + 1]["cards"].append(self.deck.pop())
        self.refresh_table(hide_dealer=True)
        await asyncio.sleep(self.DEAL_DELAY)

        self.animating = False

        if splitting_aces:
            self.update_status("Split Aces receive one card each. Moving to dealer...")
            self.animating = True
            self.lock_all_controls()
            self.animate_dealer_turn()
            return

        if calculate_hand(self.player_hands[idx]["cards"]) == 21:
            self.advance_hand_or_dealer(busted=False)
        else:
            self.update_action_buttons()
            split_hint = ", or Split again" if self.can_split() else ""
            self.update_status(
                f"Playing Hand {idx + 1}: Hit, Stand, Double Down{split_hint}."
            )

    def advance_hand_or_dealer(self, busted: bool) -> None:
        prev_idx = self.active_hand_idx

        while self.active_hand_idx + 1 < len(self.player_hands):
            self.active_hand_idx += 1
            next_hand = self.current_hand()

            if next_hand.get("split_ace") or calculate_hand(next_hand["cards"]) == 21:
                continue

            self.refresh_table(hide_dealer=True)
            self.update_action_buttons()
            prefix = f"Hand {prev_idx + 1} busted! " if busted else f"Hand {prev_idx + 1} stands. "
            split_hint = ", or Split" if self.can_split() else ""
            self.update_status(
                f"{prefix}Now playing Hand {self.active_hand_idx + 1}: "
                f"Hit, Stand, Double Down{split_hint}."
            )
            return

        self.animating = True
        self.lock_all_controls()
        self.animate_dealer_turn()

    @work(exclusive=True)
    async def animate_dealer_turn(self) -> None:
        all_busted = all(calculate_hand(h["cards"]) > 21 for h in self.player_hands)

        self.update_status("Dealer reveals hole card...")
        self.refresh_table(hide_dealer=False)
        await asyncio.sleep(self.DEALER_DRAW_DELAY)

        if not all_busted:
            while calculate_hand(self.dealer_hand) < 17:
                dealer_total = calculate_hand(self.dealer_hand)
                self.update_status(f"Dealer has {dealer_total} — drawing next card...")
                self.dealer_hand.append(self.deck.pop())
                self.refresh_table(hide_dealer=False)
                await asyncio.sleep(self.DEALER_DRAW_DELAY)

        self.animating = False
        self.settle_hands()

    def settle_hands(self) -> None:
        dealer_score = calculate_hand(self.dealer_hand)
        summaries: list[str] = []
        outcomes: list[str] = []

        for idx, hand in enumerate(self.player_hands):
            p_score = calculate_hand(hand["cards"])
            bet = hand["bet"]
            label = f"H{idx + 1}" if len(self.player_hands) > 1 else "You"

            if p_score > 21:
                self.account.losses += 1
                outcomes.append("loss")
                summaries.append(f"{label} bust (-${bet:,})")
            elif dealer_score > 21:
                self.account.wins += 1
                self.account.bankroll += bet * 2
                outcomes.append("win")
                summaries.append(f"{label} win (+${bet:,})")
            elif p_score > dealer_score:
                self.account.wins += 1
                self.account.bankroll += bet * 2
                outcomes.append("win")
                summaries.append(f"{label} win {p_score}v{dealer_score} (+${bet:,})")
            elif dealer_score > p_score:
                self.account.losses += 1
                outcomes.append("loss")
                summaries.append(f"{label} loss {p_score}v{dealer_score} (-${bet:,})")
            else:
                self.account.pushes += 1
                self.account.bankroll += bet
                outcomes.append("push")
                summaries.append(f"{label} push ($0)")

        self.end_round(" | ".join(summaries) + ".", outcomes=outcomes)

    def end_round(self, message: str, outcomes: list[str]) -> None:
        self.round_active = False
        interest_charged = self.account.apply_round_interest()
        self.account.save()
        self.set_betting_phase()
        self.update_scoreboard()
        self.clamp_bet_input()

        self.refresh_table(hide_dealer=False)
        self.animate_hand_outcomes(outcomes)

        interest_note = (
            f" (Loan interest: +${interest_charged:,} -> Debt: ${self.account.loan_debt:,})"
            if interest_charged > 0
            else ""
        )

        if self.account.bankroll <= 0 and self.account.loan_debt >= MAX_LOAN_DEBT:
            self.update_status(
                f"{message}{interest_note} Broke and maxed out on loans — click 'Fresh Reset'!"
            )
        elif self.account.bankroll <= 0:
            self.update_status(
                f"{message}{interest_note} Out of chips — borrow a loan above to continue!"
            )
        else:
            self.update_status(f"{message}{interest_note}")

    @work(exclusive=True)
    async def animate_hand_outcomes(self, outcomes: list[str]) -> None:
        class_map = {
            "win": "win-flash",
            "loss": "loss-flash",
            "push": "push-flash",
        }
        targets = [
            (self.query_one(f"#hand_{idx}_box"), class_map[outcome])
            for idx, outcome in enumerate(outcomes)
            if outcome in class_map
        ]
        if not targets:
            return

        for _ in range(3):
            if self.round_active:
                return
            for box, css_cls in targets:
                box.add_class(css_cls)
            await asyncio.sleep(0.22)

            if self.round_active:
                return
            for box, css_cls in targets:
                box.remove_class(css_cls)
            await asyncio.sleep(0.18)

        if not self.round_active:
            for box, css_cls in targets:
                box.add_class(css_cls)

    def refresh_table(self, hide_dealer: bool) -> None:
        dealer_label = self.query_one("#dealer_label", Static)
        dealer_cards = self.query_one("#dealer_cards", Static)

        if not self.dealer_hand:
            dealer_label.update("Dealer's Hand")
        elif hide_dealer:
            visible_card_score = calculate_hand([self.dealer_hand[0]])
            dealer_label.update(f"Dealer's Hand (Showing: {visible_card_score})")
        else:
            dealer_label.update(f"Dealer's Hand (Total: {calculate_hand(self.dealer_hand)})")

        dealer_cards.update(format_cards(self.dealer_hand, hide_hole_card=hide_dealer))

        is_split = len(self.player_hands) > 1
        for idx in range(MAX_HANDS):
            box = self.query_one(f"#hand_{idx}_box")
            lbl = self.query_one(f"#hand_{idx}_label", Static)
            cards_widget = self.query_one(f"#hand_{idx}_cards", Static)

            if idx >= len(self.player_hands):
                box.remove_class("active-hand")
                continue

            hand = self.player_hands[idx]
            cards = hand["cards"]
            bet = hand["bet"]
            dbl_tag = " [2x]" if hand["doubled"] else ""

            if self.round_active and not self.animating and is_split and idx == self.active_hand_idx:
                box.add_class("active-hand")
                pointer = "▶ "
            else:
                box.remove_class("active-hand")
                pointer = ""

            title = f"{pointer}Hand {idx + 1}" if is_split else "Your Hand"
            if not cards:
                lbl.update(f"{title} (Bet: ${bet:,})")
            else:
                lbl.update(
                    f"{title} — Total: {calculate_hand(cards)} | Bet: ${bet:,}{dbl_tag}"
                )
            cards_widget.update(format_cards(cards, hide_hole_card=False))

    def lock_all_controls(self) -> None:
        for widget_id in (
            "#bet_input",
            "#add_10_btn",
            "#add_50_btn",
            "#add_100_btn",
            "#all_in_btn",
            "#deal_btn",
            "#borrow_500_btn",
            "#borrow_1000_btn",
            "#pay_250_btn",
            "#pay_all_btn",
            "#reset_btn",
            "#hit_btn",
            "#stand_btn",
            "#double_btn",
            "#split_btn",
        ):
            self.query_one(widget_id).disabled = True

    def update_action_buttons(self) -> None:
        self.lock_all_controls()
        self.query_one("#hit_btn", Button).disabled = False
        self.query_one("#stand_btn", Button).disabled = False
        self.query_one("#double_btn", Button).disabled = not self.can_double_down()
        self.query_one("#split_btn", Button).disabled = not self.can_split()
        self.refresh_table(hide_dealer=True)

    def set_betting_phase(self) -> None:
        bankroll = self.account.bankroll
        loan_debt = self.account.loan_debt
        out_of_chips = bankroll <= 0
        bankrupt = out_of_chips and loan_debt >= MAX_LOAN_DEBT

        self.query_one("#bet_input", Input).disabled = out_of_chips
        self.query_one("#add_10_btn", Button).disabled = out_of_chips
        self.query_one("#add_50_btn", Button).disabled = out_of_chips
        self.query_one("#add_100_btn", Button).disabled = out_of_chips
        self.query_one("#all_in_btn", Button).disabled = out_of_chips
        self.query_one("#deal_btn", Button).disabled = out_of_chips

        self.query_one("#borrow_500_btn", Button).disabled = (loan_debt + 500 > MAX_LOAN_DEBT)
        self.query_one("#borrow_1000_btn", Button).disabled = (loan_debt + 1000 > MAX_LOAN_DEBT)
        self.query_one("#pay_250_btn", Button).disabled = (loan_debt <= 0 or bankroll <= 0)
        self.query_one("#pay_all_btn", Button).disabled = (loan_debt <= 0 or bankroll < loan_debt)
        self.query_one("#reset_btn", Button).disabled = not bankrupt

        self.query_one("#hit_btn", Button).disabled = True
        self.query_one("#stand_btn", Button).disabled = True
        self.query_one("#double_btn", Button).disabled = True
        self.query_one("#split_btn", Button).disabled = True

    def update_status(self, message: str) -> None:
        self.query_one("#status", Static).update(message)

    def update_scoreboard(self) -> None:
        active_bet = sum(h["bet"] for h in self.player_hands) if self.round_active else 0
        net_worth = self.account.bankroll - self.account.loan_debt
        self.query_one("#scoreboard", Static).update(
            f"Bankroll: ${self.account.bankroll:,} | Loan Debt: ${self.account.loan_debt:,} "
            f"(Net: ${net_worth:,}) | Active Bet: ${active_bet:,}  |  "
            f"Record — W: {self.account.wins} / L: {self.account.losses} / P: {self.account.pushes}"
        )
