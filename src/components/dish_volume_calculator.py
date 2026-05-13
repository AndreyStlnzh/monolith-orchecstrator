import numpy as np
import cv2
import pandas as pd

from pyntcloud import PyntCloud
from typing import List

from src.dto.camera_data_dto import IntrinsicData

from src.constants import CameraConstants
from src.dto.portion_dto import PortionDish
from src.dto.segmentation_data_dto import DishMaskData


class DishVolumeCalculator():
    def __init__(self, intrinsic_params: IntrinsicData) -> None:
        self.intrinsic_params: IntrinsicData = intrinsic_params
        self.transformation_mtx: None


    def calculate_volumes(
        self, 
        cloud_np: np.ndarray,
        dish_info: List[DishMaskData],
    ) -> List[PortionDish]:
        """
        После функции __cut_distinct_dish в dish_info.contour записывается облако точек определенного блюда
        """

        # combined_clooud_np = self.add_tray(cloud_np)

        # df_combined = pd.DataFrame(np.array(cloud_np).reshape(-1, 3), columns=["x", "y", "z"])
        # cloud = PyntCloud(df_combined)
        # cloud.to_file("ply/tray.ply") # Для теста. TODO: вызывает ошибку. Необходимо хранить BaseDir с помощью __file__

        # self.__mask_from_contour(dish_info)
        cutted_points = self.__cut_distinct_dish(cloud_np, dish_info)

        for i in range(len(cutted_points)):
            dish_info[i].mask = cutted_points[i]

        # i = 0
        # for dish in dish_info:
        #     if dish.mask:
        #         df_filtered_cloud = pd.DataFrame(dish.mask, columns=["x", "y", "z"])
        #         np.array(dish.mask)
        #         df_filtered_cloud = PyntCloud(df_filtered_cloud)
        #         df_filtered_cloud.to_file(f"ply/cut_[{i}].ply")
        #     i += 1

        return self.__estimate_volumes(dish_info)

    
    def add_tray(
            self,
            cloud_np: np.ndarray
    ) -> np.ndarray:
        """Функция добавления плоскости подноса в облако точек"""
        # TODO: Настроить их после вырезания подноса (уменьшить плоскость)
        width = 100
        height = 100
        num_points_x = 100
        num_points_y = 100

        # Генерация координат плоскости
        x_plane = np.linspace(-width / 2, width / 2, num_points_x)
        y_plane = np.linspace(-height / 2, height / 2, num_points_y)
        x_plane, y_plane = np.meshgrid(x_plane, y_plane)
        z_plane = np.zeros_like(x_plane)
        # z_plane -= DISTANCE_TO_TRAY

        plane_points = np.column_stack((x_plane.flatten(), y_plane.flatten(), z_plane.flatten()))  # RGBA
        combined_points = np.vstack((cloud_np, plane_points))
        # combined_points = pd.DataFrame(combined_points, columns=["x", "y", "z"])

        return combined_points


    def __cut_distinct_dish(
            self,
            cloud_np: PyntCloud,
            dish_info: List[DishMaskData],
    ) -> List:
        """
        Функция обрезания облака точек по контуру блюд
        """
        f_x, f_y, c_x, c_y = self.intrinsic_params.model_dump().values()
        filtered_points = [[] for _ in range(len(dish_info))]
        numpy_mask = [dish.mask for dish in dish_info]

        for pc_indx in range(len(cloud_np)):
            x, y, z = cloud_np[pc_indx][0], cloud_np[pc_indx][1], cloud_np[pc_indx][2]

            if z == 0:  # Проверка на деление на ноль
                continue
            
            try:
                u = int((f_x * -x / z) + c_x)
                v = int((f_y * y / z) + c_y)
            except:
                continue
            
            # if 0 <= u < mask.shape[1] and 0 <= v < mask.shape[0]:  # Проверка на границы
            for i in range(len(numpy_mask)):
                if 0 <= u < numpy_mask[i].shape[1] and 0 <= v < numpy_mask[i].shape[0]:  # Проверка на границы
                    if numpy_mask[i][v, u]:  # Проверка на маску
                        filtered_points[i].append([x, y, z])

            
            # else:
            #     print("what")
        return filtered_points


    def __estimate_volumes(
        self, 
        dish_info: List[DishMaskData]
    ) -> List[PortionDish]:
        """
        Функция подсчета объема
        Возвращает список c PortionDishDTO
        """
        portion_dishes = []
        for i in range(len(dish_info)):
            df_cloud = pd.DataFrame(dish_info[i].mask, columns=["x", "y", "z"])
            if df_cloud.empty:
                print("Пустой датафрейм. Скорее всего, блюдо не видно в " \
                "правом объективе из-за этого нет данных в облаке точек")
                volume = 0
            else:
                df_cloud = PyntCloud(df_cloud) # TODO: тут ловить ZeroDevisionError
                
                convex_hull_id = df_cloud.add_structure("convex_hull")
                convex_hull = df_cloud.structures[convex_hull_id]
                print("Объем", convex_hull.volume)
                volume = convex_hull.volume

            portion_dishes.append(
                PortionDish(
                    dish_class=dish_info[i].class_id,
                    dish_volume=int(volume),
                    portion_amount=None,
                )
            )
    
        return portion_dishes
