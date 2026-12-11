import sys

from PyQt6.QtWidgets import QApplication

from engine.game import Game
from engine.notations import get_game_from_pgn
from ui.controller import GameController

START_PGN = ""
 
def main():
    app = QApplication(sys.argv)
    game = get_game_from_pgn(START_PGN) if START_PGN else Game()
    controller = GameController(game)
    controller.view.show()
    sys.exit(app.exec())
 
 
if __name__ == "__main__":
    main()