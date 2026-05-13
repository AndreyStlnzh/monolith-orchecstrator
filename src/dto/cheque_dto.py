from typing import List
import pydantic


class DetectedDish(pydantic.BaseModel):
    id: int
    dish_class: int
    amount: float

class ChequeDTO(pydantic.BaseModel):
    detected_dish: List[DetectedDish]
