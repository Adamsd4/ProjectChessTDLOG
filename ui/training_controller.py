from ui.board_controller import BoardController


class TrainingController(BoardController):
    def __init__(self, card_set, view=None):
        super().__init__(card_set.game, view)
        self.card_set = card_set

    @property
    def game(self):
        return self.card_set.game

    @property
    def player_color(self):
        return self.card_set.player_color

    def attempt_move(self, start, target):
        pass

    def can_select(self, pos) -> bool:
        return self.game.piece_color(pos) == self.player_color

    def on_action(self, action):
        return
