"""Главное окно и переход к таблице."""
from pathlib import Path
from PyQt5 import uic
from PyQt5.QtWidgets import QMainWindow
from table_window import TableWindow


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        root = Path(__file__).resolve().parent
        uic.loadUi(str(root / 'ui' / 'main_window.ui'), self)
        self.setStyleSheet((root / 'ui' / 'style.qss').read_text('utf-8'))
        self.table_window = None
        self.tableButton.clicked.connect(self.open_table)

    def open_table(self):
        if self.table_window is None:
            self.table_window = TableWindow(self)
        self.table_window.show()
        self.table_window.raise_()
        self.table_window.activateWindow()
