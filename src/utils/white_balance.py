import cv2
import numpy as np

from src.constants import NetConstants

def is_white(frame):
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    mask = gray > NetConstants.WHITE_THRESHOLD
    white_ratio = np.sum(mask) / mask.size
    return white_ratio > NetConstants.NOT_WHITE_RATIO
