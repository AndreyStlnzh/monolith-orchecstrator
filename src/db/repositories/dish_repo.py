from typing import List
import peewee

from src.dto.dish_dto import Dish
from ..models import DishModel

# from src.logging.logger_init import logger


class DishRepo:

    class EntityAlreadyExists(Exception):
        def __init__(self, _model, *args) -> None:
            super().__init__(*args)
            self.model = _model

    class EntityDoesNotExist(Exception):
        def __init__(self, _model, *args):
            super().__init__(*args)
            self.model = _model
        
    def __init__(
        self, 
        dish_model: DishModel, 
        dish: Dish
        ) -> None:

        self.dish_model: DishModel = dish_model
        self.dish: Dish = dish


    def _dto_from_model(
        self,
        dish: DishModel,
    ) -> Dish:
        """Конвертация DishModel в Dish"""
        return Dish(
            id=dish.id,
            dish_class=dish.dish_class,
            dish_name=dish.dish_name,
            is_portionable=dish.is_portionable,
            weight_volume=dish.weight_volume,
            price=dish.price,
        )

    def get_all_dishes(self) -> List[Dish]:
        """
        Функция получения всего меню

        Returns:
            List[Dish]: список DTO
        """
        menu_items = [self._dto_from_model(menu_item) for menu_item in self.dish_model.select()]
        return menu_items
    

    def get_id_by_dish_class(
        self,
        dish_class: int
    ) -> int:
        try:
            dish: DishModel = self.dish_model.get(
                dish_class=dish_class
            )
        except peewee.DoesNotExist:
            raise self.EntityDoesNotExist(self.dish_model)

        return dish.id
    

    def get_dish_by_id(
        self,
        id: int
    ) -> Dish:
        try:
            dish: DishModel = self.dish_model.get(id)
        except peewee.DoesNotExist:
            raise self.EntityDoesNotExist(self.dish_model)

        return self._dto_from_model(dish)
    

    def is_portionable(
        self,
        dish_class: int
    ) -> bool:
        """
        Функция проверки является ли блюдо порционным
        Необходима на этапе деления блюд на порционные и не порционные
        """
        try:
            return self.dish_model.get(
                dish_class=dish_class
            ).is_portionable
        except peewee.DoesNotExist:
            raise self.EntityDoesNotExist(self.dish_model)


    def get_portion_volume_by_class(
        self,
        dish_class: int
    ) -> int:
        try:
            return self.dish_model.get(
                self.dish_model.dish_class == dish_class
            ).weight_volume
        except peewee.DoesNotExist:
            raise self.EntityDoesNotExist(self.dish_model)


    # TODO: то что ниже должно быть в бэкенде, отсюда убрать
    def create_dish(
        self,
        id: int,
        dish_class: int,
        dish_name: str,
        is_portionable: bool, 
        weight_volume: int,
        price: int,
    ) -> int:
        """Возвращает id созданной записи"""
        try:
            return self.dish_model.insert(
                id=id,
                dish_class=dish_class,
                dish_name=dish_name,
                is_portionable=is_portionable,
                weight_volume=weight_volume,
                price=price,
            ).execute()
        except peewee.IntegrityError: # Unique constraint (dish_name)
            raise self.EntityAlreadyExists(self.dish_model)


    def delete_dish_by_id(
        self,
        id: int
    ) -> None:
        try:
            menu_item: DishModel = self.dish_model.get(
                id=id
            )
            menu_item.delete_instance()
        except peewee.DoesNotExist:
            raise self.EntityDoesNotExist(self.dish_model)