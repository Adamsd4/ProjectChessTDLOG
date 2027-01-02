from openings.storage import write_game_to_json
from ui.board_controller import BoardController

GAME_STORAGE_PATH = "openings/games.json"

class GameController(BoardController):
    def __init__(self, game=None, view=None, flip_side_mode=False):
        super().__init__(game, view)
        self.flip_side_mode = flip_side_mode        # retourne le plateau après chaque coup
        self.refresh()

    def attempt_move(self, start, target):
        valid_play = self.game.play(start, target)
        if valid_play and self.flip_side_mode:
            self.flip_side()

    def can_select(self, pos):
        return self.game.has_piece(pos)

    def on_action(self, action: str):
        if action == "flip":
            self.flip_side()
        elif action == "back":
            self.unselect()
            self.game.go_backward()
        elif action == "forward":
            self.unselect()
            self.game.go_forward()
        elif action == "start":
            self.unselect()
            self.game.load_initial_node()
        elif action == "final":
            self.unselect()
            self.game.load_final_node()
        elif action == "reset":
            if self.game.game_ended:
                self.game.reset_game()
                self.unselect()
        elif action == "store":
            write_game_to_json(self.game, GAME_STORAGE_PATH)
        self.refresh()

    # _____________________ POUR LES AUTRES WIDGETS (BOUTONS, ect) ________________________________________

    def go_back(self):
        self.unselect()
        self.game.go_backward()
        self.refresh()
 
    def go_forward(self):
        self.unselect()
        self.game.go_forward()
        self.refresh()

    def go_to_start(self):
        self.unselect()
        self.game.load_initial_node()
        self.refresh()

    def go_to_end(self):
        self.unselect()
        self.game.load_final_node()
        self.refresh()

    def new_game(self):
            self.game.reset_game()
            self.unselect()
            self.refresh()
     
    def flip_board(self):
        self.flip_side()
        self.refresh()
