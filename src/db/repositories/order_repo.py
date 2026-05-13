import peewee

from src.dto.receipt_dto import OrderDTO
from ..models import OrderModel


class OrderRepo:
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
            order_model: OrderModel, 
            order_dto: OrderDTO
        ) -> None:

        self.order_model: OrderModel = order_model
        self.order_dto: OrderDTO = order_dto

    def create_order(
        self, receipt_id: int, dish_class: int, amount: int
    ) -> int:
        """
        Создаёт запись и возвращает id созданной записи.
        """
        try:
            return self.order_model.insert(
                receipt_id=receipt_id,
                dish_class=dish_class,
                amount=amount,
            ).execute()
        except peewee.IntegrityError:
            raise self.EntityAlreadyExists(self.order_model)
        
    def create_orders(self, orders: list[OrderDTO]) -> None:
        """
        Создаёт несколько записей в таблице Order за один запрос.
        """
        try:
            data = [
                {
                    "receipt_id": order.receipt_id,
                    "dish_class": order.dish_class,
                    "amount": order.amount,
                }
                for order in orders
            ]
            self.order_model.insert_many(data).execute()
        except peewee.IntegrityError:
            raise self.EntityAlreadyExists(self.order_model)

        
    def get_order(self, id: int) -> OrderDTO:
        """
        Получает по id.
        Если запись не найдена, генерирует исключение EntityDoesNotExist.
        """
        try:
            order = self.order_model.get(self.order_model.id == id)
            return self.order_dto.from_orm(order)
        except peewee.DoesNotExist:
            raise self.EntityDoesNotExist(self.order_model)
    
    def delete_order(self, id: int) -> None:
        """
        Удаляет запись по id.
        """
        try:
            query = self.order_model.get(self.order_model.id == id)
            query.delete_instance()
        except peewee.DoesNotExist:
            raise self.EntityDoesNotExist(self.order_model)
