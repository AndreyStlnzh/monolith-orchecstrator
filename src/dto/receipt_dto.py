

import datetime
import pydantic


class ReceiptDTO(pydantic.BaseModel):
    receipt_id: int
    created_at: datetime.datetime


class OrderDTO(pydantic.BaseModel):
    receipt_id: int
    dish_class: int
    amount: float
