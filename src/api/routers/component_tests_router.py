import time
from typing import List
import cv2
from fastapi import APIRouter, Depends, Response
from fastapi.responses import FileResponse

from src.components.dish_segmentation import DishSegmentation
from src.components.dish_volume_calculator import DishVolumeCalculator
from src.components.zed import Zed
from src.depends import get_dish_segmentation, get_dish_volume_calculator, get_zed_instance
from src.dto.camera_data_dto import FrameData
from src.core.system_state import system_state
from src.dto.portion_dto import PortionDish
from src.dto.segmentation_data_dto import DishMaskData

component_test_router = APIRouter(
    prefix="/component-test", 
    tags=["component-test"]
)

@component_test_router.get("/test-camera", summary="Тестирование работы камеры")
async def test_camera(
    camera: Zed = Depends(get_zed_instance),
) -> FileResponse:
    to_set = True
    if not system_state.paused.is_set():
        to_set = False # Если пайплайн не был запущен - не запускать его после

    system_state.paused.clear()
    print(f"Запрос на тестирование работы камеры принят")
    try:
        frame_data: FrameData = camera.get_frame_data()
        _, encoded_image = cv2.imencode(".jpg", frame_data.image)
        return Response(content=encoded_image.tobytes(), media_type="image/jpeg")
    finally:
        if to_set:
            system_state.paused.set()


@component_test_router.get("/test-segmentation", summary="Тестирование работы сегментации")
async def test_segmentation(
    camera: Zed = Depends(get_zed_instance),
    segmentation: DishSegmentation = Depends(get_dish_segmentation),
) -> FileResponse:
    to_set = True
    if not system_state.paused.is_set():
        to_set = False # Если пайплайн не был запущен - не запускать его после

    system_state.paused.clear()
    print(f"Запрос на тестирование работы сегментации принят")
    try:
        start = time.monotonic()
        frame_data: FrameData = camera.get_frame_data()
        image = segmentation.segmentate_and_get_mask_image(frame_data.image)
        _, encoded_image = cv2.imencode(".jpg", image)
        return Response(content=encoded_image.tobytes(), media_type="image/jpeg")
    finally:
        if to_set:
            system_state.paused.set()
            print(time.monotonic() - start)


@component_test_router.get("/test-volume-calculator", summary="Тестирование подсчета объема блюд")
async def test_volume_calculator(
    camera: Zed = Depends(get_zed_instance),
    segmentation: DishSegmentation = Depends(get_dish_segmentation),
    dish_volume_calculator: DishVolumeCalculator = Depends(get_dish_volume_calculator),
) -> List[PortionDish]:
    to_set = True
    if not system_state.paused.is_set():
        to_set = False # Если пайплайн не был запущен - не запускать его после

    system_state.paused.clear()
    print(f"Запрос на тестирование работы сегментации принят")
    try:
        start = time.monotonic()
        frame_data: FrameData = camera.get_frame_data()
        dish_masks: List[DishMaskData] = segmentation.segmentate_image(frame_data.image)
        portion_data: List[PortionDish] = \
            dish_volume_calculator.calculate_volumes(frame_data.point_cloud, dish_masks)
        print(portion_data)
        return portion_data
    finally:
        if to_set:
            system_state.paused.set()
            print(time.monotonic() - start)


@component_test_router.get("/test-perfomance", summary="Тестирование скорости работы системы")
async def test_perfomance(
    camera: Zed = Depends(get_zed_instance),
    segmentation: DishSegmentation = Depends(get_dish_segmentation),
) -> dict:
    to_set = True
    if not system_state.paused.is_set():
        to_set = False # Если пайплайн не был запущен - не запускать его после

    system_state.paused.clear()
    print(f"Запрос на тестирование работы сегментации принят")
    try:
        start = time.monotonic()
        frame_data: FrameData = camera.get_frame_data()
        time_take_frame = time.monotonic() - start
        segmentation.segmentate_image(frame_data.image)
        time_segmentation = time.monotonic() - start - time_take_frame

        return {
            "Время на взятие кадра": time_take_frame,
            "Время на сегмнтацию": time_segmentation,
        }
    finally:
        if to_set:
            system_state.paused.set()
