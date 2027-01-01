import PyQt6.QtCore as core
import PyQt6.QtGui as gui  # noqa: F401
import PyQt6.QtWidgets as wg
from layout_colorwidget import Color  # noqa: F401


class MainWindow(wg.QMainWindow):
    """
    Main window subclassed from `PyQt6.QtWidgets.QMainWindow`
    """
    def __init__(self):
        super().__init__()
        # title
        self.setWindowTitle("TACT")

        # size
        width, height = 1000, 700
        self.setMinimumSize(core.QSize(width, height))

        # layouts: vertical inside horizontal
        self.page_layout = wg.QHBoxLayout()
        self.directories_layout = wg.QVBoxLayout()
        self.page_layout.addLayout(self.directories_layout)

        # put directories in directories layout
        self.directories = [wg.QPushButton(f"Répertoire {k}") for k in range(1, 4)]
        for button in self.directories:
            button.setFixedHeight(50)
            self.directories_layout.addWidget(button)

        # put buttons in page layout
        self.main_button_names = ["JOUER", "Nouveau répertoire", "Importer partie"]
        self.main_buttons = [wg.QPushButton(name) for name in self.main_button_names]
        for button in self.main_buttons:
            self.page_layout.addWidget(button)

        self.main_widget = wg.QWidget()
        self.main_widget.setLayout(self.page_layout)
        self.setCentralWidget(self.main_widget)

chess_app = wg.QApplication([])
chess_window = MainWindow()
chess_window.show()

if __name__ == "__main__":
    # event loop
    chess_app.exec()