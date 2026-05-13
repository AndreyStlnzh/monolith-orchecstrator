from src.app.http_exceptions import EntityAlreadyExistsError, EntityDoesNotExistError
from ..repositories import ReceiptRepo


class ReceiptService:
    class EntityAlreadyExists(Exception):
        message = f"Entity with that frame uuid is already exist in table "
        def __init__(self, _model, *args) -> None:
            super().__init__(*args)
            self.model = _model

    class EntityDoesNotExist(Exception):
        message = f"Entity with that task id does not exist in table "
        def __init__(self, _model, *args) -> None:
            super().__init__(*args)
            self.model = _model

    def __init__(self, receipt_repo) -> None:
        self.receipt_repo: ReceiptRepo = receipt_repo

    def create_receipt(
        self,
    ) -> int:
        """Возвращает id созданной записи"""
        try:
            return self.receipt_repo.create_receipt()
        except self.receipt_repo.EntityAlreadyExists as e:
            raise EntityAlreadyExistsError(e.model)

    def get_receipt(self, receipt_id: int):
        """Возвращает запись по unique_id"""
        try:
            return self.receipt_repo.get_receipt(receipt_id)
        except self.receipt_repo.EntityDoesNotExist as e:
            raise EntityDoesNotExistError(e.model)

    def delete_receipt(self, receipt_id: int) -> None:
        """Удаляет запись по unique_id"""
        try:
            self.receipt_repo.delete_receipt(receipt_id)
        except self.receipt_repo.EntityDoesNotExist as e:
            raise EntityDoesNotExistError(e.model)
