from engine.board import BoardInfo
from engine.move import Move
from engine.pieces import PieceInfo
from engine.position import Position


class Game:
    def __init__(self, fen=BoardInfo.start_pos_fen):
        """Initialise un jeu d'échecs avec une position donnée en notation FEN."""
        self.position = Position(fen)
        self.initial_node = Node(None, fen)
        self.current_node = self.initial_node
        self.position_table = {Game.get_id_from_fen(fen): [self.initial_node]}

    @staticmethod
    def get_id_from_fen(fen):
        """Renvoie un identifiant unique pour une position FEN donnée, en ignorant les informations de demi-coups et de coups complets."""
        return "".join(fen.split(" ")[0:4])
    
    @property
    def board(self):
        """Renvoie l'état actuel du plateau de jeu sous forme de liste 2D."""
        return self.position.board

    @property
    def move_color(self):
        """Renvoie la couleur du joueur actuel"""
        return self.position.move_color

    @property
    def game_ended(self):
        """Renvoie True si le jeu est terminé (échec et mat, pat, etc.), sinon False."""
        return self.position.game_ended

    @property
    def winner(self):
        """Renvoie la couleur du gagnant si le jeu est terminé, sinon None."""
        return self.position.winner

    @property
    def current_marks(self):
        """Renvoie les marks de la node actuelle."""
        return self.current_node.marks

    @property
    def current_arrows(self):
        """Renvoie les arrows de la node actuelle."""
        return self.current_node.arrows

    @property
    def last_move(self):
        """Renvoie le dernier mouvement joué sous forme de tuple ((x_start, y_start), (x_target, y_target)), ou None si aucun mouvement n'a été joué."""
        move = self.current_node.previous_move
        return None if move is None else (move.start_pos, move.target_pos)
    
    @property
    def king_squares(self):
        """Renvoie les position (x, y) des rois blanc et noir."""
        return (self.position.search_king_color(PieceInfo.white),
                self.position.search_king_color(PieceInfo.black))

    def piece_color(self, pos):
        """renvoie la couleur de pièce à la position pos."""
        return PieceInfo.get_color(self.position.board[pos[0]][pos[1]])

    def has_piece(self, pos):
        """Vérifie si une pièce se trouve à une position donnée."""
        x, y = pos
        return PieceInfo.get_color(self.position.board[x][y]) != PieceInfo.empty
    
    def legal_moves(self, pos):
        """Renvoie une liste de mouvements légaux pour la pièce à la position donnée."""
        return self.position.get_piece_moves(pos[0], pos[1])

    def play(self, start, target):
        """Joue un mouvement de start à target si c'est légal, et retourne True. Sinon, retourne False."""
        if target not in self.legal_moves(start):
            return False
        self.store_move(Move(start, target, self.position.board))
        return True

    def go_forward(self):
        """"Avance d'un mouvement dans l'arbre des mouvements si possible, et retourne True. Sinon, retourne False."""
        if not self.current_node.children:
            return False
        self.load_node(self.current_node.children[0])
        return True

    def go_backward(self):
        """Recule d'un mouvement dans l'arbre des mouvements si possible, et retourne True. Sinon, retourne False."""
        if self.current_node.parent is None:
            return False
        self.load_node(self.current_node.parent)
        return True

    def cancel_annotations(self):
        """Annule toutes les annotations (flèches et marques) du nœud actuel."""
        self.current_node.arrows = []
        self.current_node.marks = []

    def store_move(self, move:Move):
        """Stocke un mouvement dans l'état actuel du jeu."""
        self.position.update_position(move)

        position_fen = self.position.get_fen()
        for child in self.current_node.children:
            if child.position_fen == position_fen:
                self.current_node = child
                return
            
        self.add_node(position_fen)
        self.current_node.previous_move = move

    def store_moves(self, move_list):
        for move in move_list:
            self.store_move(move)

    def add_node(self, position_fen):
        """Ajoute un nœud enfant à l'état actuel du jeu."""
        new_node = Node(self.current_node, position_fen)
        self.current_node.children.append(new_node)
        self.current_node = new_node

        fen_id = Game.get_id_from_fen(position_fen)
        if fen_id not in self.position_table:
            self.position_table[fen_id] = []
        self.position_table[fen_id].append(new_node)

    def load_node(self, node):
        """Charge un nœud dans le jeu."""
        self.current_node = node
        self.position = Position(node.position_fen)

    def load_initial_node(self):
        """Charge le nœud initial dans le jeu."""
        self.load_node(self.initial_node)

    def load_final_node(self):
        """Charge le nœud final dans le jeu."""
        while self.go_forward():
            continue

    def toggle_mark(self, pos):
        if pos in self.current_marks:
            self.current_node.marks.remove(pos)
        else:
            self.current_node.marks.append(pos)

    def toggle_arrow(self, start, end):
        if (start, end) in self.current_arrows:
            self.current_node.arrows.remove((start, end))
        else:
            self.current_node.arrows.append((start, end))

    def reset_game(self):
        """Réinitialise le jeu à l'état initial."""
        self.position = Position(BoardInfo.start_pos_fen)
        self.initial_node = Node(None, BoardInfo.start_pos_fen)
        self.current_node = self.initial_node
        self.position_table = {Game.get_id_from_fen(BoardInfo.start_pos_fen): [self.initial_node]}

    def handle_transpositions(self):
        """Si il y a plusieurs nodes qui correspondent à la même position alors tous les enfants de ces nodes sont conservés dans une seule node
        Ainsi on ne répète pas plusieurs fois la même information
        Potentiellement un problème si les 2 positions sont les mêmes mais pas le nombre de coups joués car les fen seraient différents"""
        for nodes in self.position_table.values():
            if len(nodes) <= 1:
                continue
            first_node = nodes[0]  # La node 0 conserve tous les enfants

            for node in nodes[1:]: 
                for child in node.children:
                    if not first_node.already_in_children(child.position_fen):
                        new_child = Node(first_node, child.position_fen)  # Calculer le nouveaux fen qui peut être différent de child.position_fen si ils n'ont pas le même nombre de coups)
                        new_child.children = child.children  # Il faudrais changer le fen aussi, Embêtant car cela se propage
                        new_child.previous_move = child.previous_move

                        first_node.children.append(new_child)

                node.children = []


class Node:
    """Représente un nœud dans l'arbre des mouvements du jeu d'échecs."""
    def __init__(self, parent, position):
        self.parent = parent
        self.position_fen = position
        self.children = []
        self.previous_move = None
        self.marks = []
        self.arrows = []

    def already_in_children(self, position_fen):
        for child in self.children:
            if Game.get_id_from_fen(child.position_fen) == Game.get_id_from_fen(position_fen):
                return True
        return False
