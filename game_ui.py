import sys

from PyQt6.QtCore import Qt, QTimer, pyqtSignal
from PyQt6.QtGui import QBrush, QColor, QPainter, QPixmap
from PyQt6.QtWidgets import (
    QApplication,
    QGraphicsItem,
    QGraphicsPixmapItem,
    QGraphicsScene,
    QGraphicsView,
    QStyle,
)

from engine.game import Game
from engine.move import Move
from engine.pieces import PieceInfo


class GameController:
    def __init__(self):
        self.game = Game()
        self.view = BoardView()
        
        self.selected_piece_pos = None
        self.valid_moves = []
        self.unselect_on_release = False

        self.view.scene.left_clicked.connect(self.on_left_click)
        self.view.scene.right_clicked.connect(self.on_right_click)
        self.view.scene.piece_released.connect(self.on_release)

        self.view.sync_board(self.game.position.board)

    def request_sync(self):
        """Attend la fin de l'événement souris Qt avant de reconstruire les pièces."""
        QTimer.singleShot(0, lambda: self.view.sync_board(self.game.position.board))

    def on_left_click(self, pos):
        if self.selected_piece_pos is None:
            self.select_piece(pos)
            self.unselect_on_release = False
        elif pos == self.selected_piece_pos:
            self.unselect_on_release = True
        else:
            self.unselect_on_release = False
            self.place_piece(pos)

    def on_release(self, pos):
        if self.selected_piece_pos is None:
            return

        if pos in self.valid_moves:
            self.place_piece(pos)
        elif pos == self.selected_piece_pos and self.unselect_on_release:
            self.unselect()
            self.request_sync()
        else:
            self.unselect_on_release = False
            self.request_sync()

    def on_right_click(self):
        self.unselect()

    def select_piece(self, pos):
        piece = self.game.position.board[pos[0]][pos[1]]

        if PieceInfo.get_color(piece) != PieceInfo.empty:
            self.selected_piece_pos =  pos
            self.valid_moves = self.game.position.get_piece_moves(pos[0], pos[1])

    def unselect(self):
        self.selected_piece_pos = None
        self.valid_moves = []
        self.unselect_on_release = False

    def place_piece(self, target_pos):
        if self.selected_piece_pos is None:
            return

        if target_pos in self.valid_moves:
            move = Move(self.selected_piece_pos, target_pos, self.game.position)
            self.game.store_move(move)
            self.unselect()
            self.request_sync()
        else:
            piece = self.game.position.board[target_pos[0]][target_pos[1]]

            if PieceInfo.get_color(piece) != PieceInfo.empty:
                self.select_piece(target_pos)
            else:
                self.unselect()


class BoardScene(QGraphicsScene):
    # Signal émis lorsqu'un pion est relâché : ((col_depart, lig_depart), (col_arrivee, lig_arrivee))
    left_clicked = pyqtSignal(tuple)
    right_clicked = pyqtSignal()
    piece_released = pyqtSignal(tuple)

    def __init__(self, square_size: int = 100):
        super().__init__(0, 0, square_size * 8, square_size * 8)
        self.square_size = square_size
        self.COLORS = {
            "light" : QColor(245, 245, 245),
            "dark" : QColor(118, 150, 86)
        }

    def drawBackground(self, painter, rect):
        super().drawBackground(painter, rect)

        painter.fillRect(rect, self.COLORS["light"])

        for y in range(8):
            for x in range(8):
                if (y + x) % 2 == 1:
                    painter.fillRect(x * self.square_size, y * self.square_size, self.square_size, self.square_size, self.COLORS["dark"])

    def pixel_to_square(self, x, y):
        return int(x // self.square_size), int(y // self.square_size)

    def square_to_pixel(self, col, row):
        return float(col * self.square_size), float(row * self.square_size)

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            col, row = self.pixel_to_square(event.scenePos().x(), event.scenePos().y())
            if 0 <= col < 8 and 0 <= row < 8:
                self.left_clicked.emit((col, row))
        elif event.button() == Qt.MouseButton.RightButton:
            self.right_clicked.emit()
            return

        super().mousePressEvent(event)

                

class PieceItem(QGraphicsPixmapItem):
    z_max = 1

    def __init__(self, pixmap: QPixmap, col: int, row: int, square_size: int =100):
        super().__init__(pixmap)
        self.square_size = square_size
        self.setPos(col * square_size, row * square_size)

        # Déplacement natif à la souris + détection stricte sur les pixels non transparents
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsMovable, True)
        self.setShapeMode(QGraphicsPixmapItem.ShapeMode.MaskShape)
        self.setCursor(Qt.CursorShape.OpenHandCursor)

    def paint(self, painter, option, widget=None):
        # Supprime le contour en pointillés noirs de sélection dessiné par défaut par Qt
        option.state &= ~QStyle.StateFlag.State_Selected
        super().paint(painter, option, widget)

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            PieceItem.z_max += 1
            self.setZValue(PieceItem.z_max)
            self.setCursor(Qt.CursorShape.ClosedHandCursor)
        super().mousePressEvent(event)

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.setCursor(Qt.CursorShape.OpenHandCursor)
            scene = self.scene()
            if isinstance(scene, BoardScene):
                # Calcule la case sous le centre du pion relâché
                centre_x = self.pos().x() + self.square_size / 2
                centre_y = self.pos().y() + self.square_size / 2
                target_square = scene.pixel_to_square(centre_x, centre_y)

                scene.piece_released.emit(target_square)

        super().mouseReleaseEvent(event)


class BoardView(QGraphicsView):
    def __init__(self, square_size: int = 100):
        super().__init__()
        self.setWindowTitle("Plateau PyQt6")
        self.resize(800, 800)

        self.square_size = square_size
        self.scene = BoardScene(square_size=square_size)
        self.setScene(self.scene)

        self.pixmap_cache: dict[int, QPixmap] = {}

        # Paramètres de rendu : lissage + suppression des traînées lors du glisser-déposer
        self.setRenderHints(
            QPainter.RenderHint.Antialiasing
            | QPainter.RenderHint.SmoothPixmapTransform
        )
        self.setViewportUpdateMode(QGraphicsView.ViewportUpdateMode.FullViewportUpdate)

        # Désactive les barres de défilement
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

        self.images = {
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
            PieceInfo.white_pawn: "images/neo/wp.png"
        }

    def get_piece_pixmap(self, piece: int) -> QPixmap:
        """Charge et redimensionne chaque image une seule fois en mémoire."""
        if piece not in self.pixmap_cache:
            path = self.images.get(piece, "")
            pixmap = QPixmap(path)

            if pixmap.isNull():
                pixmap = self.get_circle_pixmap(QColor(220, 50, 50))
            else:
                pixmap = pixmap.scaled(self.square_size, self.square_size, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)

            self.pixmap_cache[piece] = pixmap

        return self.pixmap_cache[piece]

    def get_circle_pixmap(self, color):
        pixmap = QPixmap(self.square_size, self.square_size)
        pixmap.fill(Qt.GlobalColor.transparent)
        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setBrush(QBrush(color))
        painter.setPen(Qt.PenStyle.NoPen)
        margin = int(self.square_size * 0.15)
        painter.drawEllipse(margin, margin, self.square_size - 2 * margin, self.square_size - 2 * margin)
        painter.end()
        return pixmap

    def sync_board(self, board):
        self.draw_board(board)

    def draw_board(self, board):
        for item in list(self.scene.items()):
                    if isinstance(item, PieceItem):
                        self.scene.removeItem(item)
        
        for x in range(8):
            for y in range(8):
                piece = board[x][y]
                if PieceInfo.get_color(piece) != PieceInfo.empty:
                    pixmap = self.get_piece_pixmap(piece)
                    item = PieceItem(pixmap, col=x, row=y, square_size=self.square_size)
                    self.scene.addItem(item)

    def draw_valid_moves(self, valid_moves, board):
        for (x, y) in valid_moves:
            if board[x][y] == PieceInfo.empty:
                pass # dessiner un rond
            else:
                pass # dessiner un plus grand rond


    def resizeEvent(self, event):
        """Adapte le plateau à la fenêtre tout en conservant le ratio carré."""
        super().resizeEvent(event)
        self.fitInView(self.scene.sceneRect(), Qt.AspectRatioMode.KeepAspectRatio)


def run():
    app = QApplication(sys.argv)
    controller = GameController()
    controller.view.show()
    sys.exit(app.exec())

run()