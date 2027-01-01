# access to command line arguments
import sys

import PyQt6.QtCore as core
import PyQt6.QtGui as gui
import PyQt6.QtWidgets as wg
from layout_colorwidget import Color

# also: PyQt6.QtSvg? PyQt6.QtSvgWidgets?

chess_app = wg.QApplication(sys.argv)

class MainWindow(wg.QMainWindow):
    """
    Main window class derived from `QMainWindow`
    """
    def __init__(self):
        super().__init__()
        # title
        self.setWindowTitle("Échecs")
        # size
        width, height = 800, 500
        self.setMinimumSize(core.QSize(width, height))
        # layouts
        page_layout = wg.QVBoxLayout()
        buttons_layout = wg.QHBoxLayout()
        self.stack_layout = wg.QStackedLayout()
        # nesting the layouts
        page_layout.addLayout(buttons_layout)
        page_layout.addLayout(self.stack_layout)

        # creating buttons
        button = wg.QPushButton("red")
        button.pressed.connect(self.tab_1)
        buttons_layout.addWidget(button)
        self.stack_layout.addWidget(Color("red"))

        button = wg.QPushButton("green")
        button.pressed.connect(self.tab_2)
        buttons_layout.addWidget(button)
        self.stack_layout.addWidget(Color("green"))

        button = wg.QPushButton("blue")
        button.pressed.connect(self.tab_3)
        buttons_layout.addWidget(button)
        self.stack_layout.addWidget(Color("blue"))

        center_widget = wg.QWidget()
        center_widget.setLayout(page_layout)
        self.setCentralWidget(center_widget)

    def tab_1(self):
        """
        Show tab 1
        """
        self.stack_layout.setCurrentIndex(0)

    def tab_2(self):
        """
        Show tab 2
        """
        self.stack_layout.setCurrentIndex(1)

    def tab_3(self):
        """
        Show tab 3
        """
        self.stack_layout.setCurrentIndex(2)
    
chess_window = MainWindow()
chess_window.show()


if __name__ == "__main__":
    # event loop
    chess_app.exec()
