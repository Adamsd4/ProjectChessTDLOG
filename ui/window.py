import sys

from PyQt6.QtGui import QKeySequence, QShortcut
from PyQt6.QtWidgets import (
    QApplication,
    QHBoxLayout,
    QLabel,
    QPlainTextEdit,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from engine.game import Game
from engine.notations import get_pgn_from_game
from ui.board_view import BoardView
from ui.controller import GameController

 
class MainWindow(QWidget):
    def __init__(self, game: Game):
        super().__init__()
        self.setWindowTitle("Chess")
 
        self.board = BoardView(parent=self)
        self.controller = GameController(game, self.board)
 
        # WIDGETS DE TEST
        self.status = QLabel()
        self.pgn_box = QPlainTextEdit(readOnly=True)
        back, forward = QPushButton("<"), QPushButton(">")
        flip, new = QPushButton("FLIP"), QPushButton("Nouvelle partie")
        back.clicked.connect(self.controller.go_back)
        forward.clicked.connect(self.controller.go_forward)
        flip.clicked.connect(self.controller.flip_board)
        new.clicked.connect(self.controller.new_game)

        # LAYOUT
        nav = QHBoxLayout()
        nav.addWidget(back)
        nav.addWidget(forward)
        panel = QVBoxLayout()
        panel.addWidget(self.status)
        panel.addLayout(nav)
        panel.addWidget(flip)
        panel.addWidget(new)
        panel.addWidget(self.pgn_box)
 
        layout = QHBoxLayout(self)
        layout.addWidget(self.board, stretch=1)     # l'échiquier prend la place disponible
        layout.addLayout(panel)
 
        # Raccourcis valables quelle que soit la zone qui a le focus
        QShortcut(QKeySequence("Left"), self, activated=self.controller.go_back)
        QShortcut(QKeySequence("Right"), self, activated=self.controller.go_forward)
        QShortcut(QKeySequence("Up"), self, activated=self.controller.go_to_start)
        QShortcut(QKeySequence("Down"), self, activated=self.controller.go_to_end)
        QShortcut(QKeySequence("F"), self, activated=self.controller.flip_board)
 
        # Le panneau se met à jour quand l'échiquier change
        self.controller.on_change.append(self.update_panel)
        self.update_panel()
 
    def update_panel(self):
        game = self.controller.game
        self.status.setText("Partie terminée" if game.game_ended else "Partie en cours")
        self.pgn_box.setPlainText(get_pgn_from_game(game))
 
 
def main():
    app = QApplication(sys.argv)
    game = Game()
    window = MainWindow(game)
    window.show()
    sys.exit(app.exec())
 
 
if __name__ == "__main__":
    main()