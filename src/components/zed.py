import json
from datetime import datetime

import cv2
import numpy as np
import pyzed.sl as sl

import sys
sys.path.append(".")

from src.constants import CameraConstants

from src.config import settings
from src.dto.camera_data_dto import ROI, FrameData, IntrinsicData

class Zed():

    class CameraNotFound(Exception):
        message = "Camera not detected "
        def __init__(self, *args) -> None:
            super().__init__(*args)
    
    class ParametersAreaInterestNotSet(Exception):
        message = "The parameters of the area of ​​interest are not set "
        def __init__(self, *args) -> None:
            super().__init__(*args)

    class CameraConnectionLost(Exception):
        message = "Camera connection lost "
        def __init__(self, *args) -> None:
            super().__init__(self.message, *args)
            

    def __init__(self) -> None:
        self.zed = sl.Camera()
        self.init_params = sl.InitParameters()
        self.pc_resolution = sl.Resolution()
        self.image = sl.Mat()
        self.point_cloud = sl.Mat()
        self.region_of_interest = ROI.model_validate(CameraConstants.DEFAULT_ROI)
        self.configure()

    def configure(self) -> None:
        self.init_params.camera_resolution = sl.RESOLUTION.HD1080
        self.init_params.depth_mode = sl.DEPTH_MODE.NEURAL
        self.init_params.coordinate_units = sl.UNIT.CENTIMETER
        self.init_params.coordinate_system = sl.COORDINATE_SYSTEM.RIGHT_HANDED_Y_UP
        self.init_params.depth_minimum_distance = CameraConstants.CAMERA_HEIGHT - 30
        self.init_params.depth_maximum_distance = CameraConstants.CAMERA_HEIGHT
        # self.init_params.svo_real_time_mode = True
        
        if settings.DEBUG:
            # Тест на видео
            filepath = "vid.svo"
            print("Using SVO file: {0}".format(filepath))
            self.init_params.set_from_svo_file(filepath)

        status = self.zed.open(self.init_params)
        if status != sl.ERROR_CODE.SUCCESS:
            print("Camera Open : "+repr(status)+". Exit program.")
            raise self.CameraNotFound()

        # resolution = self.zed.get_camera_information().camera_configuration.resolution
        self.pc_resolution.width = CameraConstants.PC_WIDTH
        self.pc_resolution.height = CameraConstants.PC_HEIGHT

        camera_info = self.zed.get_camera_information()
        calibration_params = camera_info.camera_configuration.calibration_parameters
        self.f_x, self.f_y = calibration_params.left_cam.fx, calibration_params.left_cam.fy
        self.c_x, self.c_y = calibration_params.left_cam.cx, calibration_params.left_cam.cy

        if settings.DEBUG:
            # съедает 1.5 секунды, если засунуть в get_frame_data
            self.zed.set_svo_position(9200)

    # TODO: Нету зоны интереса для изображений, особенно для motion_in_frames
    def get_frame_data(
        self,
    ) -> FrameData:
        if self.region_of_interest.x_top is None:
            raise self.ParametersAreaInterestNotSet()
        
        err = self.zed.grab()
        if err == sl.ERROR_CODE.SUCCESS:
            self.zed.retrieve_image(self.image, sl.VIEW.LEFT)
            self.zed.retrieve_measure(self.point_cloud, sl.MEASURE.XYZ, sl.MEM.CPU, self.pc_resolution)

            left_image: np.ndarray = self.image.get_data(deep_copy=True)
            final_image = left_image[:, :, :3]  # Удалить пиксель прозрачности

            pc_data: np.ndarray = self.point_cloud.get_data(deep_copy=True)
            point_cloud_arr = self.cut_pc_by_roi(pc_data)
            print("Shape облака точек", point_cloud_arr.shape)

            return FrameData(
                image=final_image,
                point_cloud=point_cloud_arr,
            )
        else:
            raise self.CameraConnectionLost("Camera lost during grab")

    def cut_pc_by_roi(
        self,
        point_cloud: np.ndarray
    ) -> np.ndarray:
        """Функция обрезания облака точек по зоне интереса
        Также удаляет значение прозрачности (или что это)
        Args:
            point_cloud (np.ndarray): исходное облако с shape (w, h, 4)

        Returns:
            np.ndarray: облака с точками, находящимися в ROI
        """

        mask = (
            (point_cloud[:, :, 0] >= self.region_of_interest.x_top) &
            (point_cloud[:, :, 0] <= self.region_of_interest.x_bottom) &
            (point_cloud[:, :, 1] <= self.region_of_interest.y_top) & 
            (point_cloud[:, :, 1] >= self.region_of_interest.y_bottom)
        )
        filtered_points = point_cloud[mask]
        point_cloud_arr: np.ndarray = filtered_points[:, :3]
        return point_cloud_arr

    def set_roi(
        self, 
        new_roi: ROI,
    ):
        self.region_of_interest = new_roi
        print("Новая зона интереса: ", self.region_of_interest)

    def get_roi(self) -> ROI:
        return self.region_of_interest

    def get_intrinsic_params(self) -> IntrinsicData:
        return IntrinsicData(
            f_x=self.f_x,
            f_y=self.f_y,
            c_x=self.c_x,
            c_y=self.c_y
        )

    def close_camera(self) -> None:
        self.zed.close()


def main() -> None:

    zed = Zed()
    zed.set_roi(
        x_top=-0.3,
        y_top=0.2,
        x_bottom=0.3,
        y_bottom=-0.2
    )
    f = zed.get_frame_data()
    print(f.point_cloud)
    pass


if __name__ == "__main__":
    main()
