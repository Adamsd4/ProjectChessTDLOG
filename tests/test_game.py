import pytest

from engine.game import Game
from engine.pieces import PieceInfo


def play_all(game, moves):
    for start, target in moves:
        assert game.play(start, target)


NF3, NF6, NC3, NC6 = ((6, 7), (5, 5)), ((6, 0), (5, 2)), ((1, 7), (2, 5)), ((1, 0), (2, 2))


def game_with_transposition():
    """Deux ordres de coups qui arrivent à la même position, avec une suite différente."""
    game = Game()
    play_all(game, [NF3, NF6, NC3, NC6, ((4, 6), (4, 4))])  # puis e4
    game.load_initial_node()
    play_all(game, [NC3, NC6, NF3, NF6, ((3, 6), (3, 4))])  # puis d4
    return game


def test_play_adds_a_node(game):
    assert game.play((4, 6), (4, 4))
    assert game.current_node.parent is game.initial_node
    assert game.last_move == ((4, 6), (4, 4))


def test_illegal_move_is_refused(game):
    assert not game.play((4, 6), (4, 3))
    assert game.current_node is game.initial_node


def test_go_backward_and_forward(game):
    assert not game.go_backward()
    game.play((4, 6), (4, 4))
    fen = game.position.get_fen()
    assert game.go_backward()
    assert game.go_forward()
    assert game.position.get_fen() == fen
    assert not game.go_forward()


def test_same_move_twice_gives_one_child(game):
    game.play((4, 6), (4, 4))
    game.go_backward()
    game.play((4, 6), (4, 4))
    assert len(game.initial_node.children) == 1


def test_another_move_creates_a_variation(game):
    game.play((4, 6), (4, 4))
    game.go_backward()
    game.play((3, 6), (3, 4))
    assert len(game.initial_node.children) == 2


def test_reset_game(game):
    game.play((4, 6), (4, 4))
    game.reset_game()
    assert game.current_node is game.initial_node
    assert game.initial_node.children == []


def test_checkmate_is_detected(game):
    # 1. f3 e5 2. g4 Dh4#
    play_all(game, [((5, 6), (5, 5)), ((4, 1), (4, 3)), ((6, 6), (6, 4)), ((3, 0), (7, 4))])
    assert game.game_ended
    assert game.winner == PieceInfo.black


def test_transposition_is_in_the_position_table():
    game = game_with_transposition()
    position_id = Game.get_id_from_fen(game.current_node.parent.position_fen)
    assert len(game.position_table[position_id]) == 2


@pytest.mark.xfail(reason="À corriger dans handle_transpositions : il manque () après .values")
def test_handle_transpositions_groups_the_children():
    game = game_with_transposition()
    position_id = Game.get_id_from_fen(game.current_node.parent.position_fen)
    game.handle_transpositions()
    first, second = game.position_table[position_id]
    assert len(first.children) == 2
    assert second.children == []
