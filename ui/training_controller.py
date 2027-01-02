from engine.game import Game
from ui.board_controller import BoardController


class TrainingController(BoardController):
    def __init__(self, card_set, view=None):
        self.game = Game()
        super().__init__(self.game, view)
        self.card_set = card_set

    @property
    def player_color(self):
        return self.card_set.player_color

    def attempt_move(self, start, target):
        pass

    def can_select(self, pos) -> bool:
        return self.game.piece_color(pos) == self.player_color

    def on_action(self, action):
        return

    def get_new_game(self, card):
        node = card.node
        self.game.load_final_node()
        previous_node = self.game.current_node
        previous_fen = previous_node.position_fen

        move_line = []
        while node.parent != None:
            if node.position_fen == previous_fen:
                self.game.store_moves(reversed(move_line))
                self.game.load_node(previous_node)
                return

            move_line.append(node.previous_move)
            node = node.parent
        move_line.reverse()

        self.game = Game(node.position_fen)
        for move in move_line:
            self.game.store_move(move)