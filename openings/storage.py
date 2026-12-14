import json

from engine.game import Game
from engine.notations import get_game_from_pgn, get_pgn_from_game


def get_game_id(game_number):
    """Renvoie un identifiant unique pour un jeu donné, basé sur son numéro."""
    return f"game{game_number}"


def write_game_to_json(game: Game, filename: str):
    """Écrit un jeu d'échecs dans un fichier JSON, en utilisant la notation PGN pour représenter les mouvements."""
    pgn = get_pgn_from_game(game)

    with open(filename, "r", encoding="utf-8") as file:
        try:
            games_dict = json.load(file)
        except json.JSONDecodeError:
            games_dict = {
                            "games_number": 0
                        }

        game_id = get_game_id(games_dict["games_number"])
        games_dict[game_id] = {
            "pgn": pgn
        }
        games_dict["games_number"] += 1

    with open(filename, "w", encoding="utf-8") as file:
        json.dump(games_dict, file, indent=2, ensure_ascii=False)

def load_game_from_json(filename: str, game_number=0) -> Game:
    """Charge un jeu d'échecs à partir d'un fichier JSON, en utilisant la notation PGN pour reconstruire les mouvements."""
    with open(filename, "r", encoding="utf-8") as file:
        games_dict = json.load(file)

    game_id = get_game_id(game_number)
    if game_id in games_dict:
        game = get_game_from_pgn(games_dict[game_id]["pgn"])
    else:
        game = Game()

    game.load_initial_node()
    return game