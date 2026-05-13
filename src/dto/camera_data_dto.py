import numpy as np
import pydantic


class FrameData(pydantic.BaseModel):
    model_config = pydantic.ConfigDict(arbitrary_types_allowed=True)
    
    image: np.ndarray
    point_cloud: np.ndarray

class IntrinsicData(pydantic.BaseModel):
    f_x: float
    f_y: float
    c_x: float
    c_y: float

class ROI(pydantic.BaseModel):
    x_top: float
    y_top: float
    x_bottom: float
    y_bottom: float
