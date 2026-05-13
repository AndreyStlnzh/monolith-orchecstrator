import numpy as np
import pytest
import pyzed.sl as sl

from unittest.mock import patch

from src.dto.camera_data_dto import FrameData
from src.components.zed import Zed
from src.settings import CAMERA_HEIGHT


def mock_configure(self):
    self.zed = sl.Camera()
    self.init_params = sl.InitParameters()
    self.pc_resolution = sl.Resolution()
    self.image = sl.Mat()

    self.init_params.camera_resolution = sl.RESOLUTION.HD1080
    self.init_params.depth_mode = sl.DEPTH_MODE.NEURAL
    self.init_params.coordinate_units = sl.UNIT.CENTIMETER
    self.init_params.coordinate_system = sl.COORDINATE_SYSTEM.RIGHT_HANDED_Y_UP

    self.init_params.depth_minimum_distance = CAMERA_HEIGHT - 30
    self.init_params.depth_maximum_distance = CAMERA_HEIGHT
    self.init_params.svo_real_time_mode = True
    
    # Тест на видео
    filepath = "vid.svo"
    print("Using SVO file: {0}".format(filepath))
    self.init_params.set_from_svo_file(filepath)

    status = self.zed.open(self.init_params)
    if status != sl.ERROR_CODE.SUCCESS:
        print("Camera Open : "+repr(status)+". Exit program.")
        raise self.CameraNotFound()
    
    resolution = self.zed.get_camera_information().camera_configuration.resolution
    self.pc_resolution.width = resolution.width // 4
    self.pc_resolution.height = resolution.height // 4
    camera_info = self.zed.get_camera_information()
    calibration_params = camera_info.camera_configuration.calibration_parameters
    self.f_x, self.f_y = calibration_params.left_cam.fx, calibration_params.left_cam.fy
    self.c_x, self.c_y = calibration_params.left_cam.cx, calibration_params.left_cam.cy
    self.zed.set_svo_position(9200)


class TestZedCamera:

    @patch.object(Zed, "configure", mock_configure)
    def test_get_frame_data_from_svo(self,):
        zed = Zed()  # configure() подменится
        zed.set_roi(10.0, 50.0, 10.0, 50.0)
        frame = zed.get_frame_data()
        assert frame.image is not None
        print("✅ Frame captured successfully from mock SVO")
