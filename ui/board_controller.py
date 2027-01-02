from abc import ABC, abstractmethod

from engine.game import Game
from engine.pieces import PieceInfo
from ui.board_view import BoardState, BoardView, GameResult


class BoardController(ABC):
    def __init__(self, game=None, view=None):
        
        self.game = Game() if game is None else game
        self.view = BoardView() if view is None else view
        self.on_change = []

        self.side = self.game.move_color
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

    @abstractmethod
    def attempt_move(self, start, target):
        """Le joueur joue le coup start -> target (déjà légal). Chaque mode décide quoi faire."""

    @abstractmethod
    def can_select(self, pos) -> bool:
        """En mode training le joueur peut selectionner que ses pièces. En mode jeu le joueur peut aussi sélectionner les pièces de l'adversaires"""

    @abstractmethod
    def on_action(self, action: str):
        """Executes les actions demandées lorsque le joueur appuie sur une touche"""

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
            marks=list(self.game.current_marks),
            arrows=list(self.game.current_arrows),
            result=result,
        )

    def on_left_press(self, pos):
        self.game.cancel_annotations()
        if pos is None:
            return
        if self.selected_piece_pos is not None and pos in self.valid_moves:
            self.play(pos)
        elif self.can_select(pos):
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
                self.game.toggle_mark(pos)
            else:
                self.game.toggle_arrow(self.annotation_start_pos, pos)

        self.annotation_start_pos = None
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
        self.attempt_move(self.selected_piece_pos, target)
        self.unselect()

    def flip_side(self):
        self.side = PieceInfo.black if self.side == PieceInfo.white else PieceInfo.white

