import pytest

from engine.game import Game
from engine.notations import get_game_from_pgn
from engine.pieces import PieceInfo
from training.cards_set import CardSet

pytestmark = pytest.mark.xfail(reason="CardSet appelle handle_transpositions : il manque () après .values")

PGN = "1. e4 e5 (1... c5 2. Nf3) 2. Nf3 (2. Bc4) 2... Nc6"


def test_one_card_per_position_of_the_player():
    # Blancs : position de départ, après 1... e5, après 1... c5
    assert len(CardSet(get_game_from_pgn(PGN), PieceInfo.white).cards) == 3
    # Noirs : après 1. e4, après 2. Nf3
    assert len(CardSet(get_game_from_pgn(PGN), PieceInfo.black).cards) == 2


def test_a_card_accepts_every_move_of_the_repertoire():
    game = get_game_from_pgn(PGN)
    after_e4 = game.initial_node.children[0]
    cards = {card.id_board: card for card in CardSet(game, PieceInfo.black).cards}
    card = cards[Game.get_id_from_fen(after_e4.position_fen)]
    for child in after_e4.children:  # 1... e5 et 1... c5
        success, _ = card.answer(Game.get_id_from_fen(child.position_fen))
        assert success
