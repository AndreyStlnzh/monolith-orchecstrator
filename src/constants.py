from dataclasses import dataclass
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
TMP_PATH = os.path.join(BASE_DIR, "tmp")


@dataclass(frozen=True)
class CameraConstants:
    # В 4 раза меньше, чем разрешение видео
    PC_WIDTH: int = 320 # 480 для 1080, можно попробовать
    PC_HEIGHT: int = 180 # 270

    CAMERA_HEIGHT: int = 60 # см

    DEFAULT_ROI = {
        "x_top": -30,
        "y_top": 20,
        "x_bottom": 30,
        "y_bottom": -20,
    }

@dataclass(frozen=True)
class NetConstants:
    NET_FILENAME = os.path.join(BASE_DIR, "net", "best.pt")
    CONF_THRESH: float = 0.7

    # Порог белого пикселя
    WHITE_THRESHOLD: int = 130
    # Процент "не белого" под камерой, чем больше - тем агрессивнее. Чем меньше - тем легче детектит
    NOT_WHITE_RATIO: int = 0.3

@dataclass(frozen=True)
class DishConstants:
    MAX_AMOUNT: int = 5
