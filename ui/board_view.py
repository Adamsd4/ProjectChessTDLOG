import math
from dataclasses import dataclass, field

from PyQt6.QtCore import QPointF, QRectF, QSize, Qt, pyqtSignal
from PyQt6.QtGui import QBrush, QColor, QPainter, QPen, QPixmap, QPolygonF
from PyQt6.QtWidgets import QFrame, QGraphicsScene, QGraphicsView

from engine.pieces import PieceInfo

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


COLORS = {
    "outside": QColor(49, 46, 43),
    "light": QColor(235, 236, 208),
    "dark": QColor(115, 149, 82),
    "mark": QColor(235, 97, 80, 204),
    "arrow": QColor(255, 170, 0, 163),
    "previous_move": QColor(255, 255, 50, 127),
    "selected_piece": QColor(255, 255, 50, 127),
    "valid_moves": QColor(0, 0, 0, 35),
    "held_moves": QColor(240, 240, 240, 125),
    "lose": QColor(224, 40, 40, 204),
    "win": QColor(131, 184, 79, 204),
    "draw": QColor(85, 83, 81, 204),
}
 
# Ordre d'empilement
Z_HIGHLIGHT, Z_MARK, Z_HINT, Z_PIECE, Z_ARROW, Z_FRAME, Z_RESULT, Z_HELD = 1, 2, 3, 4, 5, 5.5, 6, 7
 
IMAGES = {
    PieceInfo.black_king: "images/neo/bk.png",
    PieceInfo.black_queen: "images/neo/bq.png",
    PieceInfo.black_rook: "images/neo/br.png",
    PieceInfo.black_knight: "images/neo/bn.png",
    PieceInfo.black_bishop: "images/neo/bb.png",
    PieceInfo.black_pawn: "images/neo/bp.png",
    PieceInfo.white_king: "images/neo/wk.png",
    PieceInfo.white_queen: "images/neo/wq.png",
    PieceInfo.white_rook: "images/neo/wr.png",
    PieceInfo.white_knight: "images/neo/wn.png",
    PieceInfo.white_bishop: "images/neo/wb.png",
    PieceInfo.white_pawn: "images/neo/wp.png",
}
 
NO_PEN = QPen(Qt.PenStyle.NoPen)


class BoardScene(QGraphicsScene):
    left_pressed = pyqtSignal(object)    # (x, y) ou None
    left_released = pyqtSignal(object)
    right_pressed = pyqtSignal(object)
    right_released = pyqtSignal(object)
 
    def __init__(self, square_size: int = 100):
        super().__init__(0, 0, square_size * 8, square_size * 8)
        self.square_size = square_size
        self.side = PieceInfo.white
        self._pixmaps: dict[int, QPixmap] = {}
        self._cursor = QPointF(0, 0)
        self._held_item = None
        self._held_frame = None

    def board_to_scene(self, sq: Square) -> QPointF:
        """Coin haut-gauche de la case (coordonnées moteur -> pixels)."""
        x, y = sq if self.side == PieceInfo.white else (7 - sq[0], 7 - sq[1])
        return QPointF(x * self.square_size, y * self.square_size)
 
    def scene_to_board(self, p: QPointF) -> Square | None:
        col = math.floor(p.x() / self.square_size)
        row = math.floor(p.y() / self.square_size)
        if not (0 <= col < 8 and 0 <= row < 8):
            return None
        return (col, row) if self.side == PieceInfo.white else (7 - col, 7 - row)
 
    def _center(self, sq: Square) -> QPointF:
        h = self.square_size / 2
        return self.board_to_scene(sq) + QPointF(h, h)

    def drawBackground(self, painter, rect):
        s = self.square_size
        painter.fillRect(rect, COLORS["outside"])
        painter.fillRect(self.sceneRect(), COLORS["light"])
        for y in range(8):
            for x in range(8):
                if (x + y) % 2 == 1:
                    painter.fillRect(x * s, y * s, s, s, COLORS["dark"])

    def _pixmap(self, piece: int) -> QPixmap:
        if piece not in self._pixmaps:
            pm = QPixmap(IMAGES.get(piece, ""))
            if pm.isNull():
                pm = self._fallback_pixmap()
            else:
                pm = pm.scaled(self.square_size, self.square_size,
                               Qt.AspectRatioMode.KeepAspectRatio,
                               Qt.TransformationMode.SmoothTransformation)
            self._pixmaps[piece] = pm
        return self._pixmaps[piece]
 
    def _fallback_pixmap(self) -> QPixmap:
        s = self.square_size
        pm = QPixmap(s, s)
        pm.fill(Qt.GlobalColor.transparent)
        p = QPainter(pm)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.setBrush(QBrush(QColor(220, 50, 50)))
        p.setPen(NO_PEN)
        m = int(s * 0.15)
        p.drawEllipse(m, m, s - 2 * m, s - 2 * m)
        p.end()
        return pm

    def render_state(self, state: BoardState):
        """Reconstruit tous les items à partir de l'état (appelé après chaque changement)."""
        self.clear()
        self._held_item = None
        self._held_frame = None
        self.side = state.side
 
        if state.previous_move is not None:
            for sq in state.previous_move:
                self._add_square(sq, COLORS["previous_move"], Z_HIGHLIGHT)
        if state.selected is not None:
            self._add_square(state.selected, COLORS["selected_piece"], Z_HIGHLIGHT)
        for sq in state.marks:
            self._add_square(sq, COLORS["mark"], Z_MARK)
        for x, y in state.valid_moves:
            self._add_hint((x, y), occupied=state.board[x][y] != PieceInfo.empty)
 
        for x in range(8):
            for y in range(8):
                piece = state.board[x][y]
                if piece == PieceInfo.empty:
                    continue
                item = self.addPixmap(self._pixmap(piece))
                item.setPos(self.board_to_scene((x, y)))
                item.setZValue(Z_PIECE)
                if state.held == (x, y):
                    item.setZValue(Z_HELD)
                    self._held_item = item

        for start, end in state.arrows:
            self._add_arrow(start, end)
 
        for start, end in state.arrows:
            self._add_arrow(start, end)
 
        if self._held_item is not None:
            w = self.square_size / 16
            s = self.square_size
            self._held_frame = self.addRect(QRectF(w / 2, w / 2, s - w, s - w),
                                            QPen(COLORS["held_moves"], w), QBrush(Qt.BrushStyle.NoBrush))
            self._held_frame.setZValue(Z_FRAME)
            self._move_held(self._cursor)
 
        if state.result is not None:
            self._add_result(state.result)
 
    def _add_square(self, sq: Square, color: QColor, z: float):
        s = self.square_size
        item = self.addRect(QRectF(0, 0, s, s), NO_PEN, QBrush(color))
        item.setPos(self.board_to_scene(sq))
        item.setZValue(z)

    def _add_hint(self, sq: Square, occupied: bool):
        s = self.square_size
        c = self._center(sq)
        if not occupied:                                  # petit rond plein
            r = s / 6
            item = self.addEllipse(QRectF(c.x() - r, c.y() - r, 2 * r, 2 * r),
                                   NO_PEN, QBrush(COLORS["valid_moves"]))
        else:                                             # anneau autour de la case
            w = s // 12
            r = s / 2 - w / 2
            item = self.addEllipse(QRectF(c.x() - r, c.y() - r, 2 * r, 2 * r),
                                   QPen(COLORS["valid_moves"], w), QBrush(Qt.BrushStyle.NoBrush))
        item.setZValue(Z_HINT)

    def _add_arrow(self, start: Square, end: Square):
        s = self.square_size
        c1, c2 = self._center(start), self._center(end)
        dx, dy = c2.x() - c1.x(), c2.y() - c1.y()
        dist = math.hypot(dx, dy)
        if dist == 0:
            return
        offset = 3 * s / 8                                # la flèche démarre à côté du centre
        dist -= offset
        if dist < 5:
            return
        origin = QPointF(c1.x() + dx / (dist + offset) * offset,
                         c1.y() + dy / (dist + offset) * offset)
 
        tail_w = s / 4
        tip_w = 2 * tail_w
        tip_len = min(dist, tip_w * 3 / 4)
        tail_len = dist - tip_len
        # Flèche dessinée à l'horizontale (vers +x), puis tournée
        poly = QPolygonF([
            QPointF(0, -tail_w / 2), QPointF(tail_len, -tail_w / 2),
            QPointF(tail_len, -tip_w / 2), QPointF(dist, 0),
            QPointF(tail_len, tip_w / 2), QPointF(tail_len, tail_w / 2),
            QPointF(0, tail_w / 2),
        ])
        item = self.addPolygon(poly, NO_PEN, QBrush(COLORS["arrow"]))
        item.setPos(origin)
        item.setRotation(math.degrees(math.atan2(dy, dx)))
        item.setZValue(Z_ARROW)

    def _add_result(self, result: GameResult):
        if result.winner == PieceInfo.white:
            wc, bc = COLORS["win"], COLORS["lose"]
        elif result.winner == PieceInfo.black:
            wc, bc = COLORS["lose"], COLORS["win"]
        else:
            wc = bc = COLORS["draw"]
        self._add_square(result.white_king, wc, Z_RESULT)
        self._add_square(result.black_king, bc, Z_RESULT)

    def _move_held(self, scene_pos: QPointF):
        """Déplace seulement la pièce portée : pas besoin de tout reconstruire."""
        if self._held_item is None:
            return
        h = self.square_size / 2
        self._held_item.setPos(scene_pos.x() - h, scene_pos.y() - h)
        sq = self.scene_to_board(scene_pos)
        if sq is None:
            self._held_frame.hide()
        else:
            self._held_frame.setPos(self.board_to_scene(sq))
            self._held_frame.show()

    def mousePressEvent(self, event):
        self._cursor = event.scenePos()
        pos = self.scene_to_board(self._cursor)
        if event.button() == Qt.MouseButton.LeftButton:
            self.left_pressed.emit(pos)
        elif event.button() == Qt.MouseButton.RightButton:
            self.right_pressed.emit(pos)
        event.accept()
 
    def mouseMoveEvent(self, event):
        self._cursor = event.scenePos()
        self._move_held(self._cursor)
        event.accept()
 
    def mouseReleaseEvent(self, event):
        self._cursor = event.scenePos()
        pos = self.scene_to_board(self._cursor)
        if event.button() == Qt.MouseButton.LeftButton:
            self.left_released.emit(pos)
        elif event.button() == Qt.MouseButton.RightButton:
            self.right_released.emit(pos)
        event.accept()


class BoardView(QGraphicsView):
    action_requested = pyqtSignal(str)   # "flip", "back", "forward", "reset"
 
    KEY_ACTIONS = {  # noqa: RUF012
        Qt.Key.Key_F: "flip",
        Qt.Key.Key_Left: "back",
        Qt.Key.Key_Right: "forward",
        Qt.Key.Key_Down: "final",
        Qt.Key.Key_Up: "start",
        Qt.Key.Key_Space: "reset",
        Qt.Key.Key_S: "store"
    }
 
    def __init__(self, square_size: int = 100, parent=None):
        super().__init__(parent)
        self.setMinimumSize(480, 480)
 
        # Attention : ne pas appeler cet attribut scene : cela masquerait la méthode QGraphicsView.scene().
        self.board_scene = BoardScene(square_size)
        self.setScene(self.board_scene)
 
        self.setRenderHints(QPainter.RenderHint.Antialiasing | QPainter.RenderHint.SmoothPixmapTransform)
        self.setViewportUpdateMode(QGraphicsView.ViewportUpdateMode.FullViewportUpdate)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.setFrameShape(QFrame.Shape.NoFrame)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)

    def sizeHint(self):
        return QSize(720, 720)
 
    def render_state(self, state: BoardState):
        self.board_scene.render_state(state)
 
    def keyPressEvent(self, event):
        action = self.KEY_ACTIONS.get(event.key())
        if action is None:
            super().keyPressEvent(event)
        else:
            self.action_requested.emit(action)
            event.accept()
 
    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.fitInView(self.board_scene.sceneRect(), Qt.AspectRatioMode.KeepAspectRatio)