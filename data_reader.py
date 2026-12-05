"""Получение и проверка показаний датчиков."""
from itertools import cycle
from math import isfinite

TEST_DATA = cycle([
    '23,85,800', '24.5,62,750', '25,60,700',
    '22.8,67,520', '23.2,64,680',
])


def parse_data(line):
    parts = line.strip().split(',')
    if len(parts) != 3:
        raise ValueError('Ожидаются три значения через запятую.')
    values = tuple(float(part.strip()) for part in parts)
    if not all(isfinite(value) for value in values):
        raise ValueError('Показания должны быть конечными числами.')
    temperature, humidity, light = values
    if not 0 <= humidity <= 100 or light < 0:
        raise ValueError('Влажность: 0-100 %, освещение: не меньше 0.')
    return temperature, humidity, light


def get_data():
    # Сейчас используется подготовленная последовательность тестовых строк.
    # Arduino: открыть serial.Serial('COM3', 9600, timeout=1),
    # получить line = port.readline().decode('utf-8').strip().
    # Соединение следует держать открытым, читать в рабочем потоке Qt,
    # а затем передавать parse_data(line) в интерфейс через сигнал.
    return parse_data(next(TEST_DATA))
