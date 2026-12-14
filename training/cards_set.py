from engine.game import Game
from engine.pieces import PieceInfo
from training.card import Card


def create_cards_set(game: Game, player_color):
    card_set: list[Card] = []

    for position_id, nodes in game.position_table.items:
        if not nodes:
            continue

        node = nodes[0] # Si on arrive à la même position par plusieurs chemins (A changer pour combiner toutes les nodes) 
        white_to_move = (node.position_fen.split(" ")[1] == "w")
        position_color = PieceInfo.white if white_to_move else PieceInfo.black
        if position_color != player_color:
            continue

        if not node.childrens:
            continue

        answer_node = node.childrens[0] # Normalement il y a qu'une seule bonne réponse pour chaque question (Il faudra modifier la class Card pour accepter plusieurs réponses)
        card_set.append(Card(position_id, game.get_id_from_fen(answer_node.position_fen)))

def order_cards_set(card_set):
    """
    Il faut créer un ordre pour que position1 < position2 si on peut aller de la position 1 jusqu'à la position 2
    Ainsi lors de l'entrainement on montre les cartes dans l'ordre.
    !!! Faire attention aux transpositions !!!
    """

class CardSet:
    def __init__(self, game: Game, player_color):
        pass
