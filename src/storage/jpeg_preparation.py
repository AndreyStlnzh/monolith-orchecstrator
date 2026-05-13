import io
import numpy as np

from PIL import Image

from .data_preparation import DataPreparation

class JpegPreparation(DataPreparation):

    @classmethod
    def numpy_to_bytes(
        cls,
        image_array: np.ndarray
    ) -> bytes:
        """Подготовка изображения к отправке в minio в байтовом представлении"""
        image = Image.fromarray(image_array.astype(np.uint8))
        img_bytes = io.BytesIO()
        image.save(img_bytes, format="PNG", optimize=True) # TODO: Сделал png для обучения
        img_bytes.seek(0)
        return img_bytes.getvalue()
        
    @classmethod
    def bytes_to_numpy(
        cls,
        jpeg_bytes: bytes
    ) -> np.ndarray:
        """
        Десериализация массива из байтового представления
        """
        img = Image.open(io.BytesIO(jpeg_bytes))
        return np.array(img)
