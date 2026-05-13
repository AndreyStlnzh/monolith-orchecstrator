import asyncio
from enum import Enum
from typing import List

import cv2

from src.api.clients.cashier_client import CashierClient
from src.db.services.order_service import OrderService
from src.db.services.receipt_service import ReceiptService
from src.dto.camera_data_dto import FrameData
from src.dto.cheque_dto import ChequeDTO, DetectedDish
from src.storage.minio_client import MinioClient

from .pipeline import Pipeline
from src.core.system_state import system_state



class TrayStateEnum(str, Enum):
    IDLE = "idle"              # подноса нет, холостой ход
    DETECTING = "detecting"    # появился поднос, идет определение
    PAYMENT = "payment"        # оплата идет
    WAIT_PAYMENT_END = "wait_payment_end" # ожидание завершения оплаты

class TrayState:
    def __init__(
        self,
        status=None,
        frame_data=None,
        detected_dish=None,
    ):
        self.status: TrayStateEnum | None = status
        self.frame_data: FrameData | None = frame_data
        self.detected_dish: List[DetectedDish] | None = detected_dish


    def update(self, status=None, frame_data=None, dishes=None):
        if status is not None:
            self.status = status
        if frame_data is not None:
            self.frame_data = frame_data
        if dishes is not None:
            self.dishes = dishes


class Orchestrator:
    def __init__(
        self,
        pipeline: Pipeline,
        minio_client: MinioClient,
        cashier_client: CashierClient,
        receipt_service: ReceiptService,
        order_service: OrderService,
    ):
        self.main_pipeline = pipeline
        self.minio_client = minio_client
        self.receipt_service = receipt_service
        self.order_service = order_service
        self.cashier_client = cashier_client

        self.tray_state: TrayState = TrayState(status=TrayStateEnum.IDLE)
        self.last_cheque: ChequeDTO = None


    async def run(self):
        """Run all added tasks concurrently."""
        while True:
            await system_state.paused.wait()
            try:
                if self.tray_state.status == TrayStateEnum.IDLE:
                    await self._hande_idle()
                elif self.tray_state.status == TrayStateEnum.DETECTING:
                    await self._handle_detecting()
                elif self.tray_state.status == TrayStateEnum.PAYMENT:
                    await self._handle_payment()
                elif self.tray_state.status == TrayStateEnum.WAIT_PAYMENT_END:
                    await self._handle_payment_end_waiting()
                await asyncio.sleep(0.1)
            except Exception as e:
                print("Ошибка подсчета объема")
                raise e

    async def _hande_idle(self):
        print("idle")
        await asyncio.sleep(0.9) # 0.1 и так есть
        pipeline_res = await self.main_pipeline.run_once()
        if not pipeline_res:
            return
        frame_data, detected_dish = pipeline_res
        self.tray_state.update(
            status=TrayStateEnum.DETECTING,
            frame_data=frame_data,
            dishes=detected_dish,
        )

        print(detected_dish)
        final_cheque = ChequeDTO(detected_dish=detected_dish)
        self.cashier_client.sent_result_to_cashier(final_cheque)
        self.last_cheque = final_cheque


    async def _handle_detecting(self):
        print("detecting")
        await asyncio.sleep(0.4)  # Ждем 0.5 перед следующим кадром
        if system_state.payment_process:
            print("Переходим в состояние оплаты. Останавливаем детекцию")
            self.tray_state.update(status=TrayStateEnum.PAYMENT)
            return

        pipeline_res = await self.main_pipeline.run_once()
        if not pipeline_res:
            print("Поднос исчез")
            # Поднос исчез (или нейронка ошиблась)
            self.tray_state.update(
                status=TrayStateEnum.IDLE,
                frame_data=None,
                dishes=None,
            )
            # TODO: Отправить пустой список бэкенду или отдельный эндпоинт, что данных больше нет
            self.last_cheque = None # Обнуляем атрибуты
            self.cashier_client.sent_result_to_cashier(ChequeDTO(detected_dish=[]))
            return
        
        frame_data, detected_dish = pipeline_res
        final_cheque = ChequeDTO(detected_dish=detected_dish)

        if self.last_cheque != final_cheque:
            self.last_cheque = final_cheque
            print("Данные изменились, обновляем чек в бэкенде")
            self.tray_state.update(
                frame_data=frame_data,
                dishes=detected_dish,
            )
            self.cashier_client.sent_result_to_cashier(final_cheque)
        else:
            print("Данные не изменились, ждем следующий кадр")
            self.tray_state.update(frame_data=frame_data)


    # Заменить сетку на сетку с макаронами. Добавить вместо камеры обычную камеру.
    # Протестить как проходит пайплайн

    async def _handle_payment(self):
        print("payment")
        receipt_id = self._save_res_to_db(self.tray_state.dishes)
        print(self.tray_state.dishes)
        self._save_res_to_minio(receipt_id, self.tray_state.frame_data)
        print("Данные успешно загружены в minio")
        self.tray_state.update(status=TrayStateEnum.WAIT_PAYMENT_END)
        self.last_cheque = None # Обнуляем атрибуты
    
    async def _handle_payment_end_waiting(self):
        while True:
            await asyncio.sleep(1)
            print("payment end waiting")
            if not system_state.payment_process:
                self.tray_state = TrayState(status=TrayStateEnum.IDLE)
                break
        
        await asyncio.sleep(1) # Ожидание, пока поднос уберут



    def _save_res_to_db(
        self,
        detected_dish: List[DetectedDish],
    ) -> int:
        """Возвращает id созданного чека"""
        receipt_id = self.receipt_service.create_receipt()
        self.order_service.create_orders(receipt_id, detected_dish)
        return receipt_id


    def _save_res_to_minio(
        self,
        receipt_id: int,
        frame_data: FrameData,
    ) -> None:
        self.minio_client.upload(
            data=cv2.cvtColor(frame_data.image, cv2.COLOR_BGR2RGB), 
            filename=str(receipt_id), 
            format="jpeg"
        )
        self.minio_client.upload(frame_data.point_cloud, str(receipt_id), "ply")
