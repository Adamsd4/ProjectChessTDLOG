from engine.board import BoardInfo
from engine.pieces import PieceInfo


def test_piece_is_type_plus_color():
    piece = PieceInfo.get_piece(PieceInfo.knight, PieceInfo.white)
    assert PieceInfo.get_type(piece) == PieceInfo.knight
    assert PieceInfo.get_color(piece) == PieceInfo.white


def test_symbol_identity():
    for symbol in "PNBRQKpnbrqk":
        piece = PieceInfo.get_piece(PieceInfo.symbol_to_type(symbol), PieceInfo.symbol_to_color(symbol))
        assert PieceInfo.get_symbol(piece) == symbol


def test_opponent_color_is_an_involution():
    assert PieceInfo.opponent_color(PieceInfo.white) == PieceInfo.black
    for color in (PieceInfo.white, PieceInfo.black):
        assert PieceInfo.opponent_color(PieceInfo.opponent_color(color)) == color


def test_columns_and_rows():
    assert BoardInfo.symbol_to_column("a") == 0
    assert BoardInfo.symbol_to_column("h") == 7
    assert BoardInfo.symbol_to_row("1") == 7
    assert BoardInfo.symbol_to_row("8") == 0
    for i in range(8):
        assert BoardInfo.symbol_to_column(BoardInfo.column_to_symbol(i)) == i
        assert BoardInfo.symbol_to_row(BoardInfo.row_to_symbol(i)) == i
