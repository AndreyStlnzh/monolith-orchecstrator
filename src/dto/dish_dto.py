import pydantic


class Dish(pydantic.BaseModel):
    id: int
    dish_class: int
    dish_name: str
    is_portionable: bool
    weight_volume: int
    price: int
