from typing import List

from src.api.clients.cashier_client import CashierClient
from src.components import DishSegmentation
from src.components import DishVolumeCalculator
from src.components import Zed
from src.db.services.dish_service import DishService
from src.db.services.order_service import OrderService
from src.db.services.receipt_service import ReceiptService
from src.dto.camera_data_dto import FrameData
from src.dto.cheque_dto import ChequeDTO, DetectedDish
from src.dto.portion_dto import PortionDish
from src.dto.segmentation_data_dto import DishMaskData
from src.storage.minio_client import MinioClient
from src.utils.white_balance import is_white


class Pipeline:
    def __init__(
        self,
        camera: Zed,
        dish_segmentation: DishSegmentation,
        dish_volume_calculator: DishVolumeCalculator,
        dish_service: DishService,

    ) -> None:
        self.camera = camera
        self.dish_segmentation = dish_segmentation
        self.dish_volume_calculator = dish_volume_calculator
        self.dish_service = dish_service


    async def run_once(self) -> List:
        # print("\nPipeline run once")

        frame_data: FrameData = self.camera.get_frame_data()

        # if not is_white(frame_data.image):
        #     # Кадр белый - ничего нет
        #     return
        # print("Не белый кадр. Вероятно - поднос")
        dishes: List[DishMaskData] = self.dish_segmentation.segmentate_image(frame_data.image)
        if len(dishes) == 0:
            print("No dishes detected")
            return None
        
        not_portioned, portioned = self.divide_into_portions_and_not(dishes)

        if len(portioned) != 0:
            portion_dish_result: List[PortionDish] = self.dish_volume_calculator.calculate_volumes(
                cloud_np=frame_data.point_cloud,
                dish_info=portioned,
            )
            self.estimate_portions(portion_dish_result)
            dish_list: List[DetectedDish] = await self.sum_up_all_dish(not_portioned, portion_dish_result)

        else:
            dish_list: List[DetectedDish] = await self.sum_up_all_dish(not_portioned, [])

        return frame_data, dish_list


    def divide_into_portions_and_not(
        self, 
        dishes: List[DishMaskData]
    ) -> tuple[List[DishMaskData], List[DishMaskData]]:
        """
        Функция деления блюд на порционные и нет
        Возвращает два списка. Первый - не порционные, второй - порционные
        """
        not_portion_dishes = []
        portion_dishes = []
        for dish in dishes:
            is_portionable = self.dish_service.is_portionable(dish.class_id) # Класс - класс который в сетке
            if is_portionable:
                print(f"Добавлено порционное class {dish.class_id}")
                portion_dishes.append(
                    DishMaskData(
                        class_id=dish.class_id,
                        confidence=dish.confidence,
                        mask=dish.mask
                    )
                )
            else:
                print(f"Добавлено не порционное class {dish.class_id}")
                not_portion_dishes.append(
                    DishMaskData(
                        class_id=dish.class_id,
                        confidence=dish.confidence,
                        mask=dish.mask
                    )
                )

        return not_portion_dishes, portion_dishes
    
    def estimate_portions(
        self,
        portion_dish_result: List[PortionDish]
    ) -> None:
        """
        Функция подсчета количества порций
        """

        for portion_dish in portion_dish_result:
            one_portion_volume = self.dish_service.get_portion_volume_by_class(portion_dish.dish_class)

            volume_koef = portion_dish.dish_volume / one_portion_volume
            print("volume_koef ", volume_koef)
            if volume_koef == 0: # Это значит объем не посчитался. см. функцию __estimate_volumes
                portion_dish.portion_amount = 1
            elif volume_koef < 0.70:
                portion_dish.portion_amount = 0.5
            elif volume_koef < 1.3:
                portion_dish.portion_amount = 1
            elif volume_koef < 2.3:
                portion_dish.portion_amount = 2
            elif volume_koef < 3.3:
                portion_dish.portion_amount = 3
            else:
                print("Слишком большое значение объема")
                portion_dish.portion_amount = 0


    async def sum_up_all_dish(
        self, 
        not_portioned: List[DishMaskData], 
        portioned: List[PortionDish]
    ) -> List[DetectedDish]:
        dish_list = []
        for i in not_portioned:
            dish_list.append(
                DetectedDish(
                    id=self.dish_service.get_id_by_dish_class(i.class_id),
                    dish_class=i.class_id,
                    amount=i.amount
                )
            )

        for i in portioned:
            dish_list.append(
                DetectedDish(
                    id=self.dish_service.get_id_by_dish_class(i.dish_class),
                    dish_class=i.dish_class,
                    amount=i.portion_amount
                )
            )

        return dish_list