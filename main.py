import sys

from PyQt6.QtWidgets import QApplication

from engine.game import Game
from openings.storage import load_game_from_json
from ui.window import MainWindow

START_PGN = ""
GAME_STORAGE_PATH = "openings/games.json"
game_number = None
clear_games = True

def clear_json():
    with open(GAME_STORAGE_PATH, "w", encoding="utf-8") as _:
        pass
 
def main():
    if clear_games:
        clear_json()

    if game_number is None:
        game = Game()
    else:
        game = load_game_from_json(GAME_STORAGE_PATH, game_number)

    app = QApplication(sys.argv)
    window = MainWindow(game)
    window.show()
    sys.exit(app.exec())
 
 
if __name__ == "__main__":
    main()