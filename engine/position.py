from engine.board import BoardInfo
from engine.move import Move
from engine.pieces import PieceInfo


class Position:
    """
    Représente l'état d'une position d'échecs, y compris le plateau de jeu, le joueur à jouer,
    les droits de roque, la possibilité de prise en passant, le compteur de 50 coups et le nombre de demi-coups joués.
    """
    def __init__(self, fen=BoardInfo.start_pos_fen):
        """Initialise une position d'échecs à partir d'une chaîne FEN."""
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

        self.game_ended = False
        self.winner = None

        self.check_end_game()

    def move_piece(self, piece, start, target):
        """Déplace une pièce d'une position de départ à une position cible sur le plateau de jeu."""
        self.board[start[0]][start[1]] = PieceInfo.empty
        self.board[target[0]][target[1]] = piece

    def make_move(self, move:Move):
        """Applique un mouvement sur le plateau de jeu, en gérant les cas spéciaux tels que la prise en passant, le roque et la promotion."""
        piece = self.board[move.start_pos[0]][move.start_pos[1]]

        target_x, target_y = move.target_pos

        if move.en_passant:
            d = 1 if self.white_to_move else -1
            self.board[target_x][target_y+d] = PieceInfo.empty

        self.move_piece(piece, move.start_pos, move.target_pos)

        if move.castle:
            self.make_castle(target_x, target_y)

        if move.promotion != PieceInfo.empty:
            promotion_piece = move.promotion + self.move_color
            self.board[target_x][target_y] = promotion_piece

    def make_castle(self, target_x, target_y):
        """Effectue le mouvement du roi et de la tour lors d'un roque."""
        kingside = target_x == 6
        rook_start = (target_x + 1, target_y) if kingside else (target_x - 2, target_y)
        rook_target = (target_x - 1, target_y) if kingside else (target_x + 1, target_y)

        rook = self.board[rook_start[0]][rook_start[1]]
        self.move_piece(rook, rook_start, rook_target)

    def update_position(self, move:Move, check_result=True):
        """
        Met à jour la position après un mouvement, en gérant les droits de roque, la possibilité de
        prise en passant, le compteur de 50 coups et le nombre de demi-coups joués.
        """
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

        if check_result:
            self.check_end_game()

        if self.white_to_move:
            self.nb_moves += 1
        self.half_moves += 1

    def update_castling_rights(self, piece, start_pos, target_pos):
        """Met à jour les droits de roque en fonction du mouvement effectué."""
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

    def unmake_castle(self, target_x, target_y):
            kingside = target_x == 6
            rook_start = (target_x + 1, target_y) if kingside else (target_x - 2, target_y)
            rook_target = (target_x - 1, target_y) if kingside else (target_x + 1, target_y)
    
            rook = self.board[rook_target[0]][rook_target[1]]
            self.move_piece(rook, rook_target, rook_start)
    
    def unmake_move(self, move):
        """
        Annule un mouvement sur le plateau de jeu, en restaurant les pièces capturées et en
        gérant les cas spéciaux tels que la prise en passant, le roque et la promotion.
        """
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
            self.unmake_castle(target_x, target_y)

    def restore_position(self, move, current_state):
        """Restaure la position après un mouvement, en annulant le mouvement et en restaurant l'état précédent."""
        self.game_ended = False
        self.winner = None

        self.white_to_move = not self.white_to_move
        self.move_color = PieceInfo.white if self.white_to_move else PieceInfo.black

        self.unmake_move(move)

        self.copy_state(current_state)
        if not self.white_to_move:
            self.nb_moves -= 1
        self.half_moves -= 1

    def get_threats(self):
        """Renvoie une liste de toutes les positions menacées par les pièces adverses."""
        enemy_moves = []
        color = PieceInfo.opponent_color(self.move_color)

        for x in range(8):
            for y in range(8):
                piece = self.board[x][y]
                if PieceInfo.get_color(piece) == color:
                    enemy_moves += PieceInfo.get_valid_moves(piece, self.board, x, y, self.en_passant_file, only_threat=True)

        return enemy_moves

    def search_king(self, enemy_king=False):
        """Renvoie la position (x, y) du roi de la couleur actuelle ou du roi adverse si enemy_king est True."""
        color = PieceInfo.opponent_color(self.move_color) if enemy_king else self.move_color
        piece = PieceInfo.king + color
        for x in range(8):
            for y in range(8):
                if self.board[x][y] == piece:
                    return (x, y)
        return None

    def search_king_color(self, color):
        """Renvoie la position (x, y) du roi de la couleur spécifiée."""
        return self.search_king() if color == self.move_color else self.search_king(True)

    def get_piece_moves(self, x, y):
        """Renvoie une liste de mouvements légaux pour la pièce à la position (x, y)."""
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

    def get_all_moves(self):
        """Renvoie une liste de tous les mouvements légaux (pour le joueur qui joue)."""
        moves = []
        for x in range(8):
            for y in range(8):
                piece = self.board[x][y]
                if PieceInfo.get_color(piece) == self.move_color:
                    for target in self.get_piece_moves(x, y):
                        if PieceInfo.get_type(piece) == PieceInfo.pawn and (target[1] == 0 or target[1] == 7):  # Rajoute tous les types de promotion
                            for promotion_piece in PieceInfo.promotion_option:
                                moves.append(Move((x, y), target, self.board, promotion_piece))
                        else:
                            moves.append(Move((x, y), target, self.board))

        return moves

    def check_end_game(self):
        """Vérifie si la partie est terminée (échec et mat, pat, règle des 50 coups) et met à jour les attributs game_ended et winner en conséquence."""
        # /!\ A finir : Répetition / manque de materiel
        if not self.get_all_moves():
            self.game_ended = True
            king_pos = self.search_king()
            if king_pos in self.get_threats():
                self.winner = PieceInfo.opponent_color(self.move_color)
            else:
                self.winner = None
        elif self.fifty_move_count >= 100:
            self.game_ended = True
            self.winner = None
        else:
            self.game_ended = False
            self.winner = None

    def get_fen(self):
        """Renvoie la représentation FEN actuelle de la position."""
        fen = ""
        for y in range(8):
            empty_squares = 0
            for x in range(8):
                piece = self.board[x][y]

                if piece != 0:

                    if empty_squares != 0:
                        fen += str(empty_squares)
                        empty_squares = 0

                    fen += PieceInfo.get_symbol(piece)

                else:
                    empty_squares += 1

            if empty_squares != 0:
                fen += str(empty_squares)
            if y != 7:
                fen += "/"

        fen += " "
        fen += "w" if self.white_to_move else "b"

        fen += " "
        fen += "K" if self.white_castle_kingside else ""
        fen += "Q" if self.white_castle_queenside else ""
        fen += "k" if self.black_castle_kingside else ""
        fen += "q" if self.black_castle_queenside else ""
        fen += "-" if not (self.white_castle_kingside or self.white_castle_queenside or self.black_castle_kingside or self.black_castle_queenside) else ""

        fen += " "
        if self.en_passant_file is not None:
            pawn_y = 3 if self.white_to_move else 4
            is_en_passant = False
            if self.en_passant_file > 0:
                piece = self.board[self.en_passant_file-1][pawn_y]
                if PieceInfo.get_color(piece) == self.move_color and PieceInfo.get_type(piece) == PieceInfo.pawn:
                    is_en_passant = True
            if self.en_passant_file < 7:
                piece = self.board[self.en_passant_file+1][pawn_y]
                if PieceInfo.get_color(piece) == self.move_color and PieceInfo.get_type(piece) == PieceInfo.pawn:
                    is_en_passant = True

            if is_en_passant:
                d = -1 if self.white_to_move else 1
                fen += BoardInfo.column_to_symbol(self.en_passant_file) + BoardInfo.row_to_symbol(pawn_y + d)
            else:
                fen += "-"
        else:
            fen += "-"

        fen += f" {self.fifty_move_count} "

        fen += str(self.nb_moves)

        return fen

    def copy_state(self, state):
        """Copie l'état actuel de la position à partir d'un autre objet CurrentState."""
        self.white_castle_kingside = state.white_castle_kingside
        self.white_castle_queenside = state.white_castle_queenside
        self.black_castle_kingside = state.black_castle_kingside
        self.black_castle_queenside = state.black_castle_queenside
        self.en_passant_file = state.en_passant_file
        self.fifty_move_count = state.fifty_move_count


class CurrentState:
    """Décrit l'état actuel d'une position d'échecs, y compris les droits de roque, la possibilité de prise en passant et le compteur de 50 coups."""
    def __init__(self, position):
        """Initialise l'état actuel à partir d'une position donnée."""
        self.white_castle_kingside = position.white_castle_kingside
        self.white_castle_queenside = position.white_castle_queenside
        self.black_castle_kingside = position.black_castle_kingside
        self.black_castle_queenside = position.black_castle_queenside

        self.en_passant_file = position.en_passant_file
        self.fifty_move_count = position.fifty_move_count