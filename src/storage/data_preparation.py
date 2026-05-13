import numpy as np

from abc import ABC, abstractmethod

class DataPreparation(ABC):
    """
    Абстрактный базовый класс для подготовки данных к сохранению и восстановлению.

    Классы-наследники должны реализовать два основных метода:
    - numpy_to_bytes: сериализация numpy массива в байтовое представление для хранения или передачи.
    - bytes_to_numpy: десериализация байтов в исходный объект.

    Это обеспечивает единый интерфейс подготовки данных для различных типов файлов
    (например, .ply, .jpeg и других).

    Методы:
        numpy_to_bytes(data) -> bytes:
            Преобразует numpy массив в байтовый формат.

        bytes_to_numpy(data: bytes):
            Восстанавливает данные из байтового формата.
    """
    @classmethod
    @abstractmethod
    def numpy_to_bytes(
        cls,
        pc_points: np.ndarray
    ) -> bytes:
         """Сериализует numpy массив в байтовое представление"""
         pass
    
    @classmethod
    @abstractmethod
    def bytes_to_numpy(
        cls,
        ply_bytes: bytes
    ) -> np.ndarray:
        """Десериализует данные из байтового представления"""
        pass