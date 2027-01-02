from engine.game import Game
from engine.pieces import PieceInfo
from openings.storage import write_game_to_json
from ui.board_view import BoardState, BoardView, GameResult

GAME_STORAGE_PATH = "openings/games.json"


class GameController:
    def __init__(self, game=None, view=None):
        
        self.game = Game() if game is None else game
        self.view = BoardView() if view is None else view
        self.on_change = []

        self.flip_side_mode = False
        self.side = PieceInfo.white
        self.selected_piece_pos = None
        self.valid_moves = []
        self.held = False
        self.deselect_on_release = False
        self.annotation_start_pos = None

        scene = self.view.board_scene
        scene.left_pressed.connect(self.on_left_press)
        scene.left_released.connect(self.on_left_release)
        scene.right_pressed.connect(self.on_right_press)
        scene.right_released.connect(self.on_right_release)
        self.view.action_requested.connect(self.on_action)

        self.refresh()

    def refresh(self):
        self.view.render_state(self.build_state())
        for callback in self.on_change:
            callback()

    def build_state(self) -> BoardState:
        result = None
        if self.game.game_ended:
            white_king, black_king = self.game.king_squares
            result = GameResult(self.game.winner, white_king, black_king)
        return BoardState(
            board=self.game.board,
            side=self.side,
            previous_move=self.game.last_move,
            selected=self.selected_piece_pos,
            held=self.selected_piece_pos if self.held else None,
            valid_moves=list(self.valid_moves),
            # marks=list(self.game.marks),
            # arrows=list(self.game.arrows),
            marks=[],
            arrows=[],
            result=result,
        )

    def on_left_press(self, pos):
        self.game.cancel_annotations()
        if pos is None:
            return
        if self.selected_piece_pos is not None and pos in self.valid_moves:
            self.play(pos)
        elif self.game.has_piece(pos):
            self.deselect_on_release = pos == self.selected_piece_pos
            self.select_piece(pos)
        else:
            self.unselect()

        self.refresh()

    def on_left_release(self, pos):
        if not self.held:
            return
        
        self.held = False
        if pos in self.valid_moves:
            self.play(pos)
        elif self.deselect_on_release:
            self.unselect()
        self.refresh()

    def on_right_press(self, pos):
        self.unselect()
        if self.annotation_start_pos is None:
            self.annotation_start_pos = pos
        self.refresh()

    def on_right_release(self, pos):
        if self.annotation_start_pos is not None and pos is not None:
            if self.annotation_start_pos == pos:
                # self.game.toggle_mark(pos)
                pass
            else:
                # self.game.toggle_arrow(self.annotation_start_pos, pos)
                pass

        self.annotation_start_pos = None
        self.refresh()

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

    def select_piece(self, pos):
        self.selected_piece_pos =  pos
        self.valid_moves = self.game.legal_moves(pos)
        self.held = True
            
    def unselect(self):
        self.selected_piece_pos = None
        self.valid_moves = []
        self.held = False
        self.deselect_on_release = False

    def play(self, target):
        if self.game.play(self.selected_piece_pos, target) and self.flip_side_mode:
            self.flip_side()
        self.unselect()

    def flip_side(self):
        self.side = PieceInfo.black if self.side == PieceInfo.white else PieceInfo.white


# _____________________ POUR QUAND ON RAJOUTERA LES AUTRES WIDGETS (BOUTONS, ect) ________________________________________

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
