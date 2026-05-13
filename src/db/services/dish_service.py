from typing import List

from src.app.http_exceptions import EntityAlreadyExistsError, EntityDoesNotExistError
from src.dto.dish_dto import Dish
from ..repositories import DishRepo


class DishService:

    def __init__(self, dish_repo) -> None:
        self.dish_repo: DishRepo = dish_repo


    def get_all_dishes(
        self,
    ) -> List[Dish]:
        """Получение всего меню"""
        return self.dish_repo.get_all_dishes()


    def get_id_by_dish_class(
        self,
        dish_class: int
    ) -> int:
        try:
            return self.dish_repo.get_id_by_dish_class(dish_class)
        except self.dish_repo.EntityDoesNotExist as e:
            raise EntityDoesNotExistError(e.model)


    def get_dish_by_id(
        self,
        id: int
    ) -> Dish:
        try:
            return self.dish_repo.get_dish_by_id(id)
        except self.dish_repo.EntityDoesNotExist as e:
            raise EntityDoesNotExistError(e.model)
        

    def is_portionable(
        self,
        dish_class: int
    ) -> bool:
        try:
            print('dish_class', dish_class)
            return self.dish_repo.is_portionable(dish_class)
        except self.dish_repo.EntityDoesNotExist as e:
            raise EntityDoesNotExistError(e.model)

    def get_portion_volume_by_class(
        self,
        dish_class: int
    ) -> int:
        try:
            return self.dish_repo.get_portion_volume_by_class(dish_class)
        except self.dish_repo.EntityDoesNotExist as e:
            raise EntityDoesNotExistError(e.model)

    # TODO: то что ниже должно быть в бэкенде, отсюда убрать
    def create_menu_item(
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
            return self.dish_repo.create_dish(
                id=id,
                dish_class=dish_class,
                dish_name=dish_name,
                is_portionable=is_portionable,
                weight_volume=weight_volume,
                price=price,
            )
        except self.dish_repo.EntityAlreadyExists as e:
            raise EntityAlreadyExistsError(e.model)


    def delete_dish_by_id(
        self,
        id: int
    ) -> None:
        try:
            self.dish_repo.delete_dish_by_id(id)
        except self.dish_repo.EntityDoesNotExist as e:
            raise EntityDoesNotExistError(e.model)
