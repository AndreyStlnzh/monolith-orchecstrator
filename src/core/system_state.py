"""
Сигнальный объект для координации основного пайплайна обработки и 
запросов с API (обновить зону интереса, матрицу трансформации, 
протестировать камеру или сегментацию). Позволяет приостанавливать оркестратор
на время обработки запросов с API
"""

import asyncio


class SystemState:
    def __init__(self):
        self.paused = asyncio.Event()
        self.paused.set()  # разрешено работать

        self.payment_process = False

system_state = SystemState()
