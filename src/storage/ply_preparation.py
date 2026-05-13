import numpy as np

from .data_preparation import DataPreparation

class PlyPreparation(DataPreparation):

    @staticmethod
    def _generate_ply_content(points):
        """Функция генерации контента .ply файла"""
        header = (
            "ply\n"
            "format ascii 1.0\n"
            f"element vertex {len(points)}\n"
            "property float x\n"
            "property float y\n"
            "property float z\n"
            "end_header\n"
        )
        points_str = "\n".join(" ".join(map(str, point)) for point in points)
        return header + points_str
    

    @classmethod
    def numpy_to_bytes(
        cls,
        pc_points: np.ndarray
    ) -> bytes:
        """Подготовка облака точек к отправке в minio в байтовом представлении"""
        ply_content = cls._generate_ply_content(pc_points)
        return ply_content.encode("utf-8")
    

    @classmethod
    def bytes_to_numpy(
        cls,
        ply_bytes: bytes
    ) -> np.ndarray:
        """
        Десериализация массива из байтового представления
        """
        data = ply_bytes.decode("utf-8")
        lines = data.splitlines()
        
        # Пропускаем заголовок
        header_end = 0
        for i, line in enumerate(lines):
            if "end_header" in line:
                header_end = i + 1
                break
        
        # Считываем точки
        vertices = []
        for line in lines[header_end:]:
            if not line.strip():  # Пропускаем пустые строки
                continue
            parts = line.split()
            vertices.append([float(parts[0]), float(parts[1]), float(parts[2])])
        
        # Преобразуем вершины в массив NumPy
        vertices = np.array(vertices, dtype=np.float32)
        return vertices
