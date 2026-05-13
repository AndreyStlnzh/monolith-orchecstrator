import cv2
import open3d as o3d
import numpy as np

from src.dto.camera_data_dto import ROI, FrameData, IntrinsicData

class Camera():
    def __init__(self):
        self.cap = cv2.VideoCapture(0)

        frame_width = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        frame_height = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        self.ply = o3d.io.read_point_cloud(r"111.ply")

    def get_frame_data(self):
        ret, frame = self.cap.read()
        if not ret:
            raise Exception("Failed to capture image from camera")

        return FrameData(
            image=frame,
            point_cloud=np.asarray(self.ply.points),
        )
    
    def get_roi(self) -> ROI:
        return ROI(
            x_top=-0.3,
            x_bottom=0.3,
            y_top=0.3,
            y_bottom=-0.3,
        )
    
    def get_intrinsic_params(self) -> IntrinsicData:
        return IntrinsicData(
            f_x=1,
            f_y=1,
            c_x=1,
            c_y=1
        )