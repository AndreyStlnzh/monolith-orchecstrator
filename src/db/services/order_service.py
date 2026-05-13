from src.app.http_exceptions import EntityAlreadyExistsError, EntityDoesNotExistError

from src.dto.receipt_dto import OrderDTO
from src.dto.cheque_dto import DetectedDish
from ..repositories import OrderRepo


class OrderService:

    def __init__(self, order_repo) -> None:
        self.order_repo: OrderRepo = order_repo

    def create_orders(self, receipt_id:int, dish_list: list[DetectedDish]) -> None:
        """
        Создаёт заказы на основе receipt_id.
        """
        orders = [
            OrderDTO(
                receipt_id=receipt_id,
                dish_class=product.dish_class,
                amount=product.amount,
            )
            for product in dish_list if product.amount != 0
        ]
        try:
            self.order_repo.create_orders(orders)
        except self.order_repo.EntityAlreadyExists as e:
            raise EntityAlreadyExistsError(e.model)

    def create_order(
        self,
        receipt_id: int,
        dish_class: int,
        amount: int,
    ) -> int:
        """Возвращает id созданной записи"""
        try:
            return self.order_repo.create_order(receipt_id, dish_class, amount)
        except self.order_repo.EntityAlreadyExists as e:
            raise EntityAlreadyExistsError(e.model)

    def get_order(self, id: int):
        """Возвращает запись по id"""
        try:
            self.order_repo.get_order(id)
        except self.order_repo.EntityDoesNotExist as e:
            raise EntityDoesNotExistError(e.model)

    def delete_order(self, id: int) -> None:
        """Удаляет запись по id"""
        try:
            self.order_repo.delete_order(id)
        except self.order_repo.EntityDoesNotExist as e:
            raise EntityDoesNotExistError(e.model)
