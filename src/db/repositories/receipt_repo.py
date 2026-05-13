import peewee

from src.dto.receipt_dto import ReceiptDTO
from ..models import ReceiptModel


class ReceiptRepo:
    class EntityAlreadyExists(Exception):
        def __init__(self, _model, *args) -> None:
            super().__init__(*args)
            self.model = _model

    class EntityDoesNotExist(Exception):
        def __init__(self, _model, *args) -> None:
            super().__init__(*args)
            self.model = _model

    def __init__(
            self, 
            receipt_model: ReceiptModel, 
            receipt_dto: ReceiptDTO
        ) -> None:

        self.receipt_model: ReceiptModel = receipt_model
        self.receipt_dto: ReceiptDTO = receipt_dto

    def create_receipt(self) -> int:
        """
        Создаёт запись и возвращает receipt_id созданной записи.
        """
        try:
            instance = self.receipt_model.create()
            return instance.receipt_id
        except peewee.IntegrityError:
            raise self.EntityAlreadyExists(self.receipt_model)
        
    def get_receipt(self, receipt_id: int) -> ReceiptDTO:
        """
        Получает по receipt_id.
        Если запись не найдена, генерирует исключение EntityDoesNotExist.
        """
        try:
            receipt = self.receipt_model.get_or_none(self.receipt_model.receipt_id == receipt_id)
            return self.receipt_dto.from_orm(receipt)
        except peewee.DoesNotExist:
            raise self.EntityDoesNotExist(self.receipt_model)
    
    def delete_receipt(self, receipt_id: int) -> None:
        """
        Удаляет запись по receipt_id.
        """
        try:
            receipt  = self.receipt_model.get(self.receipt_model.receipt_id == receipt_id)
            receipt.delete_instance()
        except peewee.DoesNotExist:
            raise self.EntityDoesNotExist(self.receipt_model)
