from dataclasses import dataclass, field

from PyQt6.QtCore import QPointF, QRectF, Qt, pyqtSignal
from PyQt6.QtGui import QBrush, QColor, QPainter, QPen, QPixmap, QPolygonF
from PyQt6.QtWidgets import QFrame, QGraphicsScene, QGraphicsView

Square = tuple[int, int]
 
 
@dataclass
class GameResult:
    winner: int | None      # PieceInfo.white / PieceInfo.black / autre = nulle
    white_king: Square
    black_king: Square
 
 
@dataclass
class BoardState:
    board: list                                   # board[x][y]
    side: int                                     # couleur affichée en bas
    previous_move: tuple[Square, Square] | None = None
    selected: Square | None = None
    held: Square | None = None                    # pièce "held" à la souris
    valid_moves: list[Square] = field(default_factory=list)
    marks: list[Square] = field(default_factory=list)
    arrows: list[tuple[Square, Square]] = field(default_factory=list)
    result: GameResult | None = None


class BoardView:
    pass