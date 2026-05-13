from fastapi import APIRouter, Depends
from src.core.system_state import system_state


core_router = APIRouter(
    prefix="/core", 
    tags=["core"]
)


@core_router.post("/pause", summary="Остановить пайплайна обработки")
def pause_pipeline():
    system_state.paused.clear()
    return {"status": "paused"}


@core_router.post("/resume", summary="Возобновить пайплайн обработки")
def resume_pipeline():
    system_state.paused.set()
    return {"status": "resumed"}


@core_router.post("/payment-start", summary="Остановить работу пайплайна во время оплаты")
def payment_start():
    print("\nПриняли запрос по началу оплаты")
    system_state.payment_process = True
    return {"payment_process": "started"}


@core_router.post("/payment-end", summary="Возобновить работу пайплайна после оплаты")
def payment_end():
    """
    Возобновить работу пайплайна после оплаты
    Также используется при отмене оплаты - чтобы вернуть систему в рабочее состояние
    """
    print("Оплата завершена\n")
    system_state.payment_process = False
    return {"payment_process": "ended"}
