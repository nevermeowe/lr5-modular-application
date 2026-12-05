"""Таблица показаний и сохранение в CSV."""
import csv
import os
from pathlib import Path
import sys
import tempfile
from PyQt5 import uic
from PyQt5.QtWidgets import (
    QMainWindow, QTableWidgetItem, QHeaderView, QMessageBox,
)
from data_reader import get_data, parse_data

HEADERS = ['Температура', 'Влажность', 'Освещение']


class TableWindow(QMainWindow):
    def __init__(self, parent=None, data_path=None):
        super().__init__(parent)
        root = Path(__file__).resolve().parent
        uic.loadUi(str(root / 'ui' / 'table_window.ui'), self)
        folder = Path(sys.executable).parent if getattr(sys, 'frozen', False) else root
        self.data_path = Path(data_path) if data_path else folder / 'data.csv'
        self.tableWidget.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.readButton.clicked.connect(self.read_data)
        self.saveButton.clicked.connect(self.save_data)
        self.pathLabel.setText('Файл: ' + self.data_path.name)
        self.pathLabel.setToolTip(str(self.data_path))
        self.load_saved()
        self.update_count()

    def update_count(self):
        self.countLabel.setText(f'Записей: {self.tableWidget.rowCount()}')

    def append_row(self, values):
        row = self.tableWidget.rowCount()
        self.tableWidget.insertRow(row)
        for column, value in enumerate(values):
            self.tableWidget.setItem(row, column, QTableWidgetItem(f'{value:g}'))
        self.tableWidget.scrollToBottom()
        self.update_count()

    def load_saved(self):
        if not self.data_path.exists():
            return
        try:
            with self.data_path.open(newline='', encoding='utf-8-sig') as file:
                reader = csv.reader(file)
                if next(reader, None) != HEADERS:
                    raise ValueError('Заголовок CSV не соответствует таблице.')
                # Сначала проверить все строки, затем менять таблицу.
                rows = [parse_data(','.join(row)) for row in reader if row]
            for row in rows:
                self.append_row(row)
            self.statusLabel.setText('Ранее сохранённые показания загружены.')
        except (OSError, ValueError, UnicodeError, csv.Error) as error:
            self.statusLabel.setText('Ошибка чтения CSV: ' + str(error))

    def read_data(self):
        try:
            values = get_data()
        except (OSError, ValueError) as error:
            QMessageBox.warning(self, 'Ошибка получения данных', str(error))
            return
        self.append_row(values)
        self.statusLabel.setText('Добавлена новая запись. Нажмите «Сохранить».')

    def save_data(self):
        temporary = None
        try:
            # Временный файл предотвращает потерю старого CSV при ошибке записи.
            with tempfile.NamedTemporaryFile(
                mode='w', newline='', encoding='utf-8-sig',
                dir=self.data_path.parent, suffix='.tmp', delete=False,
            ) as file:
                temporary = Path(file.name)
                writer = csv.writer(file)
                writer.writerow(HEADERS)
                for row in range(self.tableWidget.rowCount()):
                    writer.writerow([
                        self.tableWidget.item(row, column).text()
                        for column in range(3)
                    ])
            os.replace(temporary, self.data_path)
            self.statusLabel.setText('Данные сохранены в data.csv.')
        except (OSError, csv.Error) as error:
            QMessageBox.warning(self, 'Ошибка сохранения', str(error))
        finally:
            if temporary is not None and temporary.exists():
                temporary.unlink()
