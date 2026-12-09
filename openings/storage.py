import json

from engine.game import Game
from engine.notations import get_game_from_pgn, get_pgn_from_game


def write_game_to_json(game: Game, filename: str):
    pgn = get_pgn_from_game(game)

    game_dict = {
        "pgn": pgn
    }

    with open(filename, "w", encoding="utf-8") as file:
        json.dump(game_dict, file, indent=2, ensure_ascii=False)

def load_game_from_json(filename: str) -> Game:
    with open(filename, "r", encoding="utf-8") as file:
        game_dict = json.load(file)

    game = get_game_from_pgn(game_dict["pgn"])
    game.load_initial_node()
    return game