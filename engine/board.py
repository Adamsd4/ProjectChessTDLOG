class BoardInfo:
    start_pos_fen = "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"

    string_column = "abcdefgh"
    h1 = (7, 7)
    a1 = (0, 7)
    h8 = (7, 0)
    a8 = (0, 0)

    @staticmethod
    def symbol_to_column(symbol):
        """Convertit un symbole de colonne (a-h) en un index de colonne (0-7)."""
        return BoardInfo.string_column.index(symbol)

    @staticmethod
    def symbol_to_row(symbol):
        """Convertit un symbole de rangée (1-8) en un index de rangée (0-7)."""
        return 8 - int(symbol)

    @staticmethod
    def column_to_symbol(column):
        """Convertit un index de colonne (0-7) en un symbole de colonne (a-h)."""
        return BoardInfo.string_column[column]

    @staticmethod
    def row_to_symbol(row):
        """Convertit un index de rangée (0-7) en un symbole de rangée (1-8)."""
        return str(8 - row)

    @staticmethod
    def square_name(pos):
        return BoardInfo.column_to_symbol(pos[0])+BoardInfo.row_to_symbol(pos[1])