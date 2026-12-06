import sys

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QBrush, QColor, QPainter, QPixmap
from PyQt6.QtWidgets import (
    QApplication,
    QGraphicsItem,
    QGraphicsPixmapItem,
    QGraphicsScene,
    QGraphicsView,
    QStyle,
)

from board import Board
from move import Move
from pieces import PieceInfo


class GameController:
    def __init__(self):
        self.board = Board()
        self.view = BoardView()
        
        self.selected_piece_pos = None
        self.valid_moves = []

        self.init_board()

        self.view.scene.left_clicked.connect(self.on_left_click)
        self.view.scene.right_clicked.connect(self.on_right_click)
        self.view.scene.piece_released.connect(self.on_release)

    def init_board(self):
        for y in range(8):
            for x in range(8):
                piece = self.board.board[x][y]
                if piece != PieceInfo.empty:
                    self.view.add_piece(piece, x, y)

    def on_left_click(self, pos):
        if self.selected_piece_pos is None:
            self.select_piece(pos)
        elif pos == self.selected_piece_pos:
            self.unselect()
        else:
            self.place_piece(pos)

    def on_release(self, pos):
        if self.select_piece is None:
            return

        if pos in self.valid_moves:
            self.place_piece(pos)
        else:
            self.move_visual_piece(self.selected_piece_pos, self.selected_piece_pos)

    def on_right_click(self):
        self.unselect()

    def select_piece(self, pos):
        piece = self.board.board[pos[0]][pos[1]]

        if PieceInfo.get_color(piece) != PieceInfo.empty:
            self.selected_piece_pos =  pos
            self.valid_moves = self.board.get_piece_moves(pos[0], pos[1])

    def unselect(self):
        self.selected_piece_pos = None
        self.valid_moves = []

    def place_piece(self, target_pos):
        if self.selected_piece_pos is None:
            return

        if target_pos in self.valid_moves:
            move = Move(self.selected_piece_pos, target_pos, self.board.board)
            self.board.update_position(move)

            self.remove_visual_piece(target_pos)
            self.move_visual_piece(self.selected_piece_pos, target_pos)
            self.unselect()
        else:
            piece = self.board.board[target_pos[0]][target_pos[1]]

            if PieceInfo.get_color(piece) != PieceInfo.empty:
                self.select_piece(target_pos)
            else:
                self.unselect()

    def get_piece_from_pos(self, pos):
        for item in self.view.scene.items():
            if isinstance(item, PieceItem) and item.current_square == pos:
                return item
        return None

    def move_visual_piece(self, start_pos, target_pos):
        piece = self.get_piece_from_pos(start_pos)
        if piece is not None:
            x, y = self.view.scene.square_to_pixel(target_pos[0], target_pos[1])
            piece.setPos(x, y)
            piece.current_square = target_pos

    def remove_visual_piece(self, pos):
        if pos == self.selected_piece_pos:
            return
        captured_piece = self.get_piece_from_pos(pos)
        if captured_piece is not None:
            self.view.scene.removeItem(captured_piece)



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

    def __init__(self, image_path: str, col: int, row: int, square_size: int =100):
        pixmap = QPixmap(image_path)

        # Fallback visuel si le fichier PNG est introuvable
        if pixmap.isNull():
            pixmap = QPixmap(square_size, square_size)
            pixmap.fill(Qt.GlobalColor.transparent)
            painter = QPainter(pixmap)
            painter.setRenderHint(QPainter.RenderHint.Antialiasing)
            painter.setBrush(QBrush(QColor(220, 50, 50)))
            painter.setPen(Qt.PenStyle.NoPen)
            margin = int(square_size * 0.15)
            painter.drawEllipse(margin, margin, square_size - 2 * margin, square_size - 2 * margin)
            painter.end()
        else:
            pixmap = pixmap.scaled(square_size, square_size, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)

        super().__init__(pixmap)
        self.square_size = square_size
        self.current_square = (col, row)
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

    def add_piece(self, piece, col, row):
        piece = PieceItem(self.images[piece], col=col, row=row, square_size=self.square_size)
        self.scene.addItem(piece)
        return piece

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