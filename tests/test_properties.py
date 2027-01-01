"""
Techniques de test du cours :
  - composition à l'identité : g(f(x)) == x
  - oracle : comparaison avec une implémentation de référence (python-chess)
  - tests aléatoires avec hypothesis (@given)
  - énumération : toutes les pièces sur toutes les cases
"""
import chess
import hypothesis.strategies as strats
import pytest
from hypothesis import given, settings

from engine.game import Game
from engine.notations import (
    get_game_from_pgn,
    get_move_from_notation,
    get_notation_from_move,
    get_pgn_from_game,
)
from engine.pieces import PieceInfo
from engine.position import CurrentState, Position
from tests.helpers import START_FENS, move_to_uci, play_random_game
from training.card import Card

# Une partie aléatoire = une position de départ + des entiers qui choisissent chaque coup
fens = strats.sampled_from(START_FENS)
random_choices = strats.lists(strats.integers(min_value=0, max_value=10_000), max_size=40)


# ---------- Composition à l'identité ----------

@given(fen=fens, choices=random_choices)
@settings(max_examples=50, deadline=None)
def test_fen_identity(fen, choices):
    position, _, _ = play_random_game(choices, fen)
    final_fen = position.get_fen()
    assert Position(final_fen).get_fen() == final_fen


@given(fen=fens, choices=random_choices)
@settings(max_examples=50, deadline=None)
def test_make_then_unmake_identity(fen, choices):
    """Jouer un coup puis l'annuler redonne la même position (l'ancien bug du roque)."""
    position, _, _ = play_random_game(choices, fen)
    fen_before = position.get_fen()
    for move in position.get_all_moves():
        state = CurrentState(position)
        position.update_position(move, check_result=False)
        position.restore_position(move, state)
        assert position.get_fen() == fen_before, move_to_uci(move)


@given(fen=fens, choices=random_choices)
@settings(max_examples=30, deadline=None)
def test_notation_identity(fen, choices):
    """Coup -> notation -> coup."""
    position, _, _ = play_random_game(choices, fen)
    for move in position.get_all_moves():
        found = get_move_from_notation(position, get_notation_from_move(position, move))
        assert found is not None
        assert move_to_uci(found) == move_to_uci(move)


@given(choices=random_choices)
@settings(max_examples=30, deadline=None)
def test_pgn_identity(choices):
    """Partie -> PGN -> partie : on retrouve la même position finale."""
    position, _, played = play_random_game(choices)
    if not played:
        return
    game = Game()
    for move in played:
        game.store_move(move)

    loaded = get_game_from_pgn(get_pgn_from_game(game))
    while loaded.go_forward():
        pass
    assert loaded.position.get_fen() == position.get_fen()


# ---------- Oracle : python-chess ----------

@given(fen=fens, choices=random_choices)
@settings(max_examples=50, deadline=None)
def test_same_legal_moves_as_python_chess(fen, choices):
    position, reference, _ = play_random_game(choices, fen)
    assert {move_to_uci(move) for move in position.get_all_moves()} == {move.uci() for move in reference.legal_moves}


@given(fen=fens, choices=random_choices)
@settings(max_examples=50, deadline=None)
def test_same_board_as_python_chess(fen, choices):
    """Mêmes pièces, même joueur au trait et mêmes droits de roque."""
    position, reference, _ = play_random_game(choices, fen)
    assert position.get_fen().split()[:3] == reference.fen().split()[:3]


@given(fen=fens, choices=random_choices)
@settings(max_examples=30, deadline=None)
def test_same_notation_as_python_chess(fen, choices):
    """Sans les + et #, que nous n'écrivons pas encore."""
    position, reference, _ = play_random_game(choices, fen)
    for move in position.get_all_moves():
        expected = reference.san(chess.Move.from_uci(move_to_uci(move))).rstrip("+#")
        assert get_notation_from_move(position, move) == expected


# ---------- Énumération ----------

@pytest.mark.parametrize("piece_type, chess_type", [
    (PieceInfo.knight, chess.KNIGHT),
    (PieceInfo.bishop, chess.BISHOP),
    (PieceInfo.rook, chess.ROOK),
    (PieceInfo.queen, chess.QUEEN),
    (PieceInfo.king, chess.KING),
])
def test_piece_moves_from_every_square(piece_type, chess_type):
    piece = PieceInfo.get_piece(piece_type, PieceInfo.white)
    for x in range(8):
        for y in range(8):
            board = [[PieceInfo.empty] * 8 for _ in range(8)]
            board[x][y] = piece
            moves = set(PieceInfo.get_valid_moves(piece, board, x, y, None))

            square = chess.square(x, 7 - y)
            reference = chess.Board(None)
            reference.set_piece_at(square, chess.Piece(chess_type, chess.WHITE))
            expected = {(chess.square_file(s), 7 - chess.square_rank(s)) for s in reference.attacks(square)}
            assert moves == expected, (x, y)


# ---------- Carte Anki ----------

@given(answers=strats.lists(strats.booleans()))
def test_score_stays_between_0_and_100(answers):
    card = Card("position", ["solution"])
    for good in answers:
        card.answer("solution" if good else "autre")
        assert 0 <= card.score <= 100
        assert card.score % 10 == 0


@given(tens=strats.integers(min_value=0, max_value=9))
def test_delay_grows_with_the_score(tens):
    assert Card.score_to_delay(10 * tens + 10) > Card.score_to_delay(10 * tens)
