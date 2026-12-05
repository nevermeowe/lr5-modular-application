"""Проверка интерфейса и CSV: main.py --self-test <папка результатов>."""
import csv
import json
from pathlib import Path
import sys
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFontDatabase, QFont
from PyQt5.QtTest import QTest
from data_reader import parse_data
from table_window import TableWindow


def verify(app, window):
    index = sys.argv.index('--self-test')
    out = Path(sys.argv[index + 1]).resolve()
    out.mkdir(parents=True, exist_ok=True)
    checks = []
    try:
        # У offscreen-платформы Qt на Windows нет системного списка шрифтов.
        if app.platformName() == 'offscreen':
            for name in ['segoeui.ttf', 'segoeuib.ttf']:
                QFontDatabase.addApplicationFont('C:/Windows/Fonts/' + name)
            app.setFont(QFont('Segoe UI', 10))
        app.processEvents()
        window.grab().save(str(out / 'main_window.png'))
        QTest.mouseClick(window.tableButton, Qt.LeftButton)
        app.processEvents()
        table = window.table_window
        assert table is not None and table.isVisible()
        table.tableWidget.setRowCount(0)
        table.data_path = out / 'data.csv'
        checks.append('Кнопка главного окна открывает таблицу.')
        for _ in range(5):
            QTest.mouseClick(table.readButton, Qt.LeftButton)
        assert table.tableWidget.rowCount() == 5
        assert table.tableWidget.item(0, 0).text() == '23'
        assert table.tableWidget.item(0, 1).text() == '85'
        assert table.tableWidget.item(0, 2).text() == '800'
        checks.append('Пять нажатий добавили пять корректных строк.')
        for _ in range(2):
            QTest.mouseClick(table.saveButton, Qt.LeftButton)
        with table.data_path.open(encoding='utf-8-sig', newline='') as file:
            rows = list(csv.reader(file))
        assert len(rows) == 6 and rows[0] == ['Температура', 'Влажность', 'Освещение']
        assert rows[1] == ['23', '85', '800']
        checks.append('CSV содержит заголовок и пять строк без дубликатов.')
        restored = TableWindow(data_path=table.data_path)
        assert restored.tableWidget.rowCount() == 5
        restored.close()
        table.close()
        QTest.mouseClick(window.tableButton, Qt.LeftButton)
        assert window.table_window is table and table.tableWidget.rowCount() == 5
        checks.append('Повторное открытие и чтение CSV сохраняют показания.')
        for bad in ['1,2', '1,2,3,4', 'NaN,60,700', '25,101,700', '25,60,-1']:
            try:
                parse_data(bad)
            except ValueError:
                pass
            else:
                raise AssertionError('Приняты неверные данные: ' + bad)
        checks.append('Некорректные строки и значения отклоняются.')
        app.processEvents()
        table.grab().save(str(out / 'table_window.png'))
        result = dict(success=True, frozen=bool(getattr(sys, 'frozen', False)), checks=checks)
        code = 0
    except Exception as error:
        result = dict(success=False, error=repr(error), checks=checks)
        code = 1
    (out / 'verification.json').write_text(
        json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
    app.closeAllWindows()
    return code
