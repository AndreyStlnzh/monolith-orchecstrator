from typing import List
from fastapi import APIRouter, Depends

from src.db.services import DishService
from src.depends import get_dish_service
from src.core.system_state import system_state
from src.dto.dish_dto import Dish

dish_router = APIRouter(
    prefix="/dish", 
    tags=["dish"]
)


@dish_router.post("/get-all-dishes", summary="Получить все блюда")
async def get_all_dishes(
    dish_service: DishService = Depends(get_dish_service),
) -> List[Dish]:
    """Получить все блюда"""
    print(f"Запрос на получение всех блюд")
    return dish_service.get_all_dishes()


@dish_router.post("/add-dish", summary="Добавление блюда в локальную БД")
async def add_dish(
    dish: Dish,
    dish_service: DishService = Depends(get_dish_service),
) -> dict:
    """Добавить блюдо в базу данных"""
    print(f"Запрос на добавление блюда в базу данных")
    print(dish.model_dump().values())
    id = dish_service.create_menu_item(**dish.model_dump())
    return {
        "status": "success",
        "message": f"Created dish with id {id}",
    }


@dish_router.post("/delete-dish-by-id", summary="Удаление блюда с БД")
async def delete_dish_by_id(
    id: int, 
    dish_service: DishService = Depends(get_dish_service),
) -> dict:
    """Удалить блюдо с БД"""
    print(f"Запрос на удалениен блюда с базы данных принят")
    dish_service.delete_dish_by_id(id)
    return {
        "status": "success",
        "message": f"Deleted dish with id {id}",
    }

@dish_router.get("/get-dish-by-id", summary="Получение блюда с меню")
async def get_dish_by_id(
    id: int,
    dish_service: DishService = Depends(get_dish_service),
) -> Dish:
    """Получить блюдо по id"""
    print(f"Принят запрос на получение блюда по id")

    return dish_service.get_dish_by_id(
        id=id, 
    )
