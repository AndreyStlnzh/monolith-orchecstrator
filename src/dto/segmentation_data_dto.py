from typing import List
import numpy as np
import pydantic


class DishMaskData(pydantic.BaseModel):
    model_config = pydantic.ConfigDict(arbitrary_types_allowed=True)

    class_id: int
    confidence: float
    mask: np.ndarray
    
    amount: int = 1 # Количество порций блюда. Данный сервис возвращает всегда 1. Поле необходимо для дальнейших подсчетов
