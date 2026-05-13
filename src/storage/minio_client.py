import os
import minio
import numpy as np

from io import BytesIO
from typing import Literal
from .ply_preparation import PlyPreparation
from .jpeg_preparation import JpegPreparation
from src.config import settings

class MinioClient:
    def __init__(self):
        if settings.DEBUG:
            return
        
        self._minio_client = minio.Minio(
            **settings.get_minio_client_settings()
        )

        if not self._minio_client.bucket_exists(settings.MINIO_BUCKET):
            self._minio_client.make_bucket(settings.MINIO_BUCKET)

        self._bucket_name = settings.MINIO_BUCKET


    def upload(
        self,
        data: np.ndarray,
        filename: str,
        format: Literal["ply", "jpeg"]
    ) -> str:
        """Функция загрузки облака точек в minio

        Args:
            data (np.ndarray): данные для загрузки (облако точек, изображение)
            folder (FolderPath): папка загрузки ('full', 'empty', 'ground_data')
            filename (str): название файла
            format (Literal["ply", "jpeg"]): Формат выходного файла ('ply' или 'jpeg')

        Returns:
            str: путь до файла в minio 
        """
        if settings.DEBUG:
            return "test_path"
        
        if format == "ply":
            bytes = PlyPreparation.numpy_to_bytes(data)
            minio_path = f"point_clouds/{filename}.ply"
        elif format == "jpeg":
            bytes = JpegPreparation.numpy_to_bytes(data)
            minio_path = f"images/{filename}.png"

        self._minio_client.put_object(
            bucket_name=self._bucket_name,
            object_name=minio_path,
            data=BytesIO(bytes),
            length=len(bytes)
        )

        return minio_path


    def download(
        self,
        filename: str,
        format: Literal["ply", "jpeg"],
    ) -> np.ndarray:
        """Функция скачивания облака
        Функция для скачивания файла напрямую в память, не скачивая его на ЖД

        Args:
            folder (FolderPath): папка загрузки ('calculation', 'registration', 'ground_data')
            filename (str): название файла
            format (Literal["ply", "jpeg"]): Формат выходного файла ('ply' или 'jpeg')

        Returns:
            np.ndarray: облако точек либо изображение
        """
        if format == "ply":
            minio_path = f"point_clouds/{filename}.ply"
        elif format == "jpeg":
            minio_path = f"images/{filename}.jpeg"

        # Получаем объект как поток данных
        response = self._minio_client.get_object(self._bucket_name, minio_path)
        bytes = response.read()

        if format == "ply":
            numpy_data = PlyPreparation.bytes_to_numpy(bytes)
        elif format == "jpeg":
            numpy_data = JpegPreparation.bytes_to_numpy(bytes)

        return numpy_data
        
    
    def delete_file(
        self,
        filename: str
    ):
        self._minio_client.remove_object(
            bucket_name=self._bucket_name,
            object_name=filename
    )

    def get_file_data(
            self,
            filename: str
    ):
        return self._minio_client.stat_object(
            bucket_name=self._bucket_name,
            object_name=filename
        )

    def get_file_size_mb(
            self,
            filename: str
    ):
        return self.get_file_data(f"{os.path.splitext(filename)[0]}/{filename}").size / 1024 / 1024
