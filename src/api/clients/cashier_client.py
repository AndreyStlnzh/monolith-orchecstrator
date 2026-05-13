import numpy as np
import requests


from src.app.http_exceptions import ExternalServiceError
from src.dto.cheque_dto import ChequeDTO
from src.config import settings

class CashierClient:
    _cashier_url = f"http://{settings.CASHIER_URL}"
    
    def __init__(self) -> None:
        pass

    def sent_result_to_cashier(
        self, 
        cheque: ChequeDTO,
    ):
        
        print("Отправляем чек бэкенду", self._cashier_url)
        print("Отправили ", cheque.model_dump())
        response = requests.post(f"{self._cashier_url}/menu/get-cheque-item",
                                json=cheque.model_dump())
        
        print("Cashier status_code = ", response.status_code)
        if response.status_code != 200:
            raise ExternalServiceError(response.json())
            
        
        print("Cashier принял и сохранил результаты")
