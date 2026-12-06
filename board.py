from move import Move
from pieces import PieceInfo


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


class Board:
    def __init__(self, fen=BoardInfo.start_pos_fen):
        self.board = [[PieceInfo.empty for _ in range(8)] for _ in range(8)]

        sections = fen.split(" ")
        x = 0
        y = 0
        for c in sections[0]:
            if c == "/":
                y += 1
                x = 0
            elif c.isdigit():
                x += int(c)
            else:
                piece = PieceInfo.symbol_to_type(c) + PieceInfo.symbol_to_color(c)
                self.board[x][y] = piece
                x += 1

        self.white_to_move = (sections[1] == "w")
        self.move_color = PieceInfo.white if self.white_to_move else PieceInfo.black

        self.white_castle_kingside = "K" in sections[2]
        self.white_castle_queenside = "Q" in sections[2]
        self.black_castle_kingside = "k" in sections[2]
        self.black_castle_queenside = "q" in sections[2]

        self.en_passant_file = None
        self.fifty_move_count = 0
        self.nb_moves = 1
        self.half_moves = 0

        if len(sections) > 3:
            file_name = sections[3][0]
            if file_name in BoardInfo.string_column:
                self.en_passant_file = BoardInfo.string_column.index(file_name)

        if len(sections) > 4:
            self.fifty_move_count = int(sections[4])
        if len(sections) > 5:
            self.nb_moves = int(sections[5])
            self.half_moves = (self.nb_moves-1)*2 + (not self.white_to_move) # Correspond au nombre de demi coups joués

    def move_piece(self, piece, start, target):
        self.board[start[0]][start[1]] = PieceInfo.empty
        self.board[target[0]][target[1]] = piece

    def make_move(self, move:Move):
        piece = self.board[move.start_pos[0]][move.start_pos[1]]

        target_x, target_y = move.target_pos

        if move.en_passant:
            d = 1 if self.white_to_move else -1
            self.board[target_x][target_y+d] = PieceInfo.empty

        self.move_piece(piece, move.start_pos, move.target_pos)

        if move.castle:
            kingside = target_x == 6
            rook_start = (target_x + 1, target_y) if kingside else (target_x - 2, target_y)
            rook_target = (target_x - 1, target_y) if kingside else (target_x + 1, target_y)

            rook = self.board[rook_start[0]][rook_start[1]]
            self.move_piece(rook, rook_start, rook_target)

        if move.promotion != PieceInfo.empty:
            promotion_piece = move.promotion + self.move_color
            self.board[target_x][target_y] = promotion_piece

    def update_position(self, move:Move):
        piece = self.board[move.start_pos[0]][move.start_pos[1]]

        self.make_move(move)

        if PieceInfo.get_type(piece) == PieceInfo.pawn and abs(move.target_pos[1] - move.start_pos[1]) == 2:
            self.en_passant_file = move.target_pos[0]
        else:
            self.en_passant_file = None

        self.update_castling_rights(piece, move.start_pos, move.target_pos)

        # Update 50 move counter
        if move.captured_piece != PieceInfo.empty or PieceInfo.get_type(piece) == PieceInfo.pawn:
            self.fifty_move_count = 0
        else:
            self.fifty_move_count += 1

        self.white_to_move = not self.white_to_move
        self.move_color = PieceInfo.white if self.white_to_move else PieceInfo.black

        if self.white_to_move:
            self.nb_moves += 1
        self.half_moves += 1

    def update_castling_rights(self, piece, start_pos, target_pos):
        if PieceInfo.get_type(piece) == PieceInfo.king:
            if self.white_to_move:
                self.white_castle_kingside = False
                self.white_castle_queenside = False
            else:
                self.black_castle_kingside = False
                self.black_castle_queenside = False

        h1 = (7, 7)
        a1 = (0, 7)
        h8 = (7, 0)
        a8 = (0, 0)
        if target_pos == h1 or start_pos == h1:
            self.white_castle_kingside = False
        if target_pos == a1 or start_pos == a1:
            self.white_castle_queenside = False
        if target_pos == h8 or start_pos == h8:
            self.black_castle_kingside = False
        if target_pos == a8 or start_pos == a8:
            self.black_castle_queenside = False

    def unmake_move(self, move):
        moved_piece = self.board[move.target_pos[0]][move.target_pos[1]]

        if move.promotion != PieceInfo.empty:
            moved_piece = PieceInfo.pawn + self.move_color

        self.move_piece(moved_piece, move.target_pos, move.start_pos)

        capture_square_x, capture_square_y = move.target_pos
        if move.en_passant:
            capture_square_y = capture_square_y + (1 if self.white_to_move else -1)

        self.board[capture_square_x][capture_square_y] = move.captured_piece

        if move.castle:
            target_x, target_y = move.target_pos
            kingside = target_x == 6
            rook_start = (target_x + 1, target_y) if kingside else (target_x - 2, target_y)
            rook_target = (target_x - 1, target_y) if kingside else (target_x + 1, target_y)
            rook = self.board[rook_target[0]][rook_target[1]]
            self.move_piece(rook, rook_target, rook_start)

    def get_threats(self):
        enemy_moves = []
        color = PieceInfo.opponent_color(self.move_color)

        for x in range(8):
            for y in range(8):
                piece = self.board[x][y]
                if PieceInfo.get_color(piece) == color:
                    enemy_moves += PieceInfo.get_valid_moves(piece, self.board, x, y, self.en_passant_file, all_threat=True)

        return enemy_moves

    def search_king(self):
        piece = PieceInfo.king + self.move_color
        for x in range(8):
            for y in range(8):
                if self.board[x][y] == piece:
                    return (x, y)
        return None

    def get_piece_moves(self, x, y):
        piece = self.board[x][y]

        if PieceInfo.get_color(piece) != self.move_color:
            return []

        valid_targets = PieceInfo.get_valid_moves(piece, self.board, x, y , self.en_passant_file)

        valid_moves = []
        for target in valid_targets:
            move = Move((x, y), target, self.board)

            self.make_move(move)

            king_pos = self.search_king()
            if king_pos not in self.get_threats():
                valid_moves.append(target)

            self.unmake_move(move)


        if PieceInfo.get_type(piece) == PieceInfo.king:
            enemy_threats = self.get_threats()
            if (x, y) not in enemy_threats:
                castle_kingside = (self.move_color == PieceInfo.white and self.white_castle_kingside) or (self.move_color == PieceInfo.black and self.black_castle_kingside)
                if castle_kingside:  # noqa: SIM102
                    if not any((self.board[col][y] != PieceInfo.empty or (col, y) in enemy_threats) for col in range(x + 1, 7)):
                        valid_moves.append((6, y))

                castle_queenside = (self.move_color == PieceInfo.white and self.white_castle_queenside) or (self.move_color == PieceInfo.black and self.black_castle_queenside)
                if castle_queenside:  # noqa: SIM102
                    if not any((self.board[col][y] != PieceInfo.empty or (col, y) in enemy_threats) for col in range(x - 1, 1, -1)) and self.board[1][y] == PieceInfo.empty:
                        valid_moves.append((2, y))

        return valid_moves