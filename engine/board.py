class BoardInfo:
    start_pos_fen = "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"

    string_column = "abcdefgh"
    h1 = (7, 7)
    a1 = (0, 7)
    h8 = (7, 0)
    a8 = (0, 0)

    @staticmethod
    def symbol_to_column(symbol):
        return BoardInfo.string_column.index(symbol)

    @staticmethod
    def symbol_to_row(symbol):
        return 8 - int(symbol)

    @staticmethod
    def column_to_symbol(column):
        return BoardInfo.string_column[column]

    @staticmethod
    def row_to_symbol(row):
        return str(8 - row)