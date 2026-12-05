"""Точка входа приложения. Запуск: python main.py."""
import sys
from PyQt5.QtWidgets import QApplication
from PyQt5.QtGui import QFont
from main_window import MainWindow


def main():
    app = QApplication(sys.argv)
    app.setStyle('Fusion')
    app.setFont(QFont('Tahoma', 10))
    app.setApplicationName('Мониторинг микроклимата')
    window = MainWindow()
    window.show()
    if '--self-test' in sys.argv:
        from self_test import verify
        return verify(app, window)
    return app.exec_()


if __name__ == '__main__':
    sys.exit(main())
