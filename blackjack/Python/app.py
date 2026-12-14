from textual.app import App, ComposeResult
from textual.widgets import Footer, Header

from game_widget import BlackjackGame


class BlackjackApp(App):
    CSS = """
    BlackjackGame {
        padding: 1 2;
        overflow-y: auto;
    }
    #scoreboard {
        text-style: bold;
        color: $accent;
        margin-bottom: 1;
    }
    #betting_row {
        height: auto;
        margin-bottom: 1;
    }
    #loan_row {
        height: auto;
        margin-bottom: 1;
    }
    #bet_input {
        width: 22;
        margin-right: 1;
    }
    #player_hands_grid {
        grid-size: 2;
        grid-gutter: 1;
        height: auto;
        margin-bottom: 1;
    }
    .hand-box {
        border: round $primary;
        padding: 1;
        margin-bottom: 1;
        height: auto;
    }
    .player-hand {
        margin-bottom: 0;
    }
    .active-hand {
        border: heavy $accent;
    }
    .win-flash {
        border: heavy #00ff5f;
        background: #003311;
    }
    .loss-flash {
        border: heavy #ff3333;
        background: #330000;
    }
    .push-flash {
        border: heavy #ffaa00;
        background: #332200;
    }
    .hidden {
        display: none;
    }
    .section-title {
        text-style: bold;
        margin-bottom: 1;
    }
    .cards-display {
        height: 5;
    }
    #controls {
        height: auto;
        margin-bottom: 1;
    }
    Button {
        margin-right: 1;
    }
    #status {
        padding: 1;
        border: solid $secondary;
        text-style: bold;
    }
    """

    BINDINGS = [
        ("d", "deal", "Deal"),
        ("h", "hit", "Hit"),
        ("s", "stand", "Stand"),
        ("r", "double", "Double Down"),
        ("p", "split", "Split"),
        ("q", "quit", "Quit"),
    ]

    def compose(self) -> ComposeResult:
        yield Header()
        yield BlackjackGame()
        yield Footer()

    def action_deal(self) -> None:
        self.query_one(BlackjackGame).start_deal()

    def action_hit(self) -> None:
        self.query_one(BlackjackGame).hit()

    def action_stand(self) -> None:
        self.query_one(BlackjackGame).stand()

    def action_double(self) -> None:
        self.query_one(BlackjackGame).double_down()

    def action_split(self) -> None:
        self.query_one(BlackjackGame).split_hand()
