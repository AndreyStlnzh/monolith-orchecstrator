import pydantic


class PortionDish(pydantic.BaseModel):
    dish_class: int
    dish_volume: int
    portion_amount: float | None


class TransformationDTO(pydantic.BaseModel):
    transformation_mtx: list
