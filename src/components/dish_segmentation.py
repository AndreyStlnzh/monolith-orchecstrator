import cv2
import numpy as np

from typing import List
from ultralytics import YOLO

from src.constants import NetConstants
from src.dto.segmentation_data_dto import DishMaskData

class DishSegmentation():
    def __init__(self) -> None:
        self.__model = YOLO(NetConstants.NET_FILENAME)


    def segmentate_image(
        self,
        image: np.ndarray,
    ) -> List[DishMaskData]:
        result = self._predict(image)

        dishes: List[DishMaskData] = []
        if len(result) == 0:
            return dishes
        confs = result.cpu().boxes.conf.numpy()
        classes = result.cpu().boxes.cls.numpy()

        masks = result.cpu().masks.data
        for i in range(len(masks)):
            print(f'Класс: {classes[i]}, Уверенность: {confs[i]}, {self.__model.names[classes[i]]}')
            mask = masks[i].numpy()
            mask_resized = cv2.resize(mask, (image.shape[1], image.shape[0]), interpolation=cv2.INTER_NEAREST)
            # mask_np = (mask * 255).astype(np.uint8)
            # cv2.imwrite(f"mask_{i}.png", mask_np)
            dishes.append(DishMaskData(
                class_id=classes[i],
                confidence=confs[i],
                mask=mask_resized,
            ))

        return dishes

    # TODO: Внедрить motion_in_frames
    # Продумать логику с продолжением детекции даже после успешной детекции (проверка, не добавились ли блюда)
    def segmentate_and_get_mask_image(
        self,
        image: np.ndarray,
    ) -> np.ndarray:
        names = self.__model.names
        num_classes = len(self.__model.names)
        print("Всего классов: ", num_classes)
        colors = {i: np.random.randint(0, 255, (3,), dtype=np.uint8).tolist() for i in range(num_classes)}
        
        results = self._predict(image)
        overlay = image.copy()
        alpha = 0.5  # Прозрачность маски

        for result in results:
            for mask, class_id in zip(result.masks.xy, result.boxes.cls):
                class_id = int(class_id)
                color = colors[class_id]
                
                mask_points = np.array(mask, dtype=np.int32)
                cv2.fillPoly(overlay, [mask_points], color)
                
                # Обводка маски
                cv2.polylines(overlay, [mask_points], isClosed=True, color=(0, 0, 0), thickness=2)

                # Подпись класса по центру маски
                M = cv2.moments(mask_points)
                if M["m00"] != 0:
                    cX = int(M["m10"] / M["m00"])
                    cY = int(M["m01"] / M["m00"])
                    cv2.putText(overlay, str(class_id), (cX, cY), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 2)
        
        i = image.copy()
        # Наложение изображений
        cv2.addWeighted(overlay, alpha, image, 1-alpha, 0, i)

        
        return i

    def _predict(
            self, 
            image: np.ndarray
    ):
        return self.__model(image, conf=NetConstants.CONF_THRESH)[0] # Так как изображение одно
