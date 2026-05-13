"""
Роуты настройки системы
Данные роуты предназначены для настройки системы. Обязательны при первом запуске системы
Также имеются роуты get_ для демонстрации данных
"""
from fastapi import APIRouter, Depends, Response
import numpy as np

from src.components.zed import Zed
from src.db.services import TransformationService
from src.depends import get_transformation_service, get_zed_instance
from src.dto.camera_data_dto import ROI, FrameData, IntrinsicData
from src.core.system_state import system_state
from src.dto.portion_dto import TransformationDTO
from src.utils.horizont_finder import find_pc_transformation


setup_router = APIRouter(
    prefix="/setup", 
    tags=["setup"]
)


@setup_router.get("/get-region-of-interest", summary="Получение зоны интереса")
async def get_region_of_interest(
    camera: Zed = Depends(get_zed_instance),
) -> ROI:
    """Получить зону интереса"""
    to_set = True
    if not system_state.paused.is_set():
        to_set = False

    system_state.paused.clear()
    print(f"Запрос на получение зоны интереса принят")
    try:
        roi: ROI = camera.get_roi()
    finally:
        if to_set:
            system_state.paused.set()
    
    return roi


@setup_router.post("/set-region-of-interest", summary="Изменить зону интереса")
async def set_region_of_interest(
    new_roi: ROI,
    camera: Zed = Depends(get_zed_instance),
) -> ROI:
    """Получить зону интереса"""
    to_set = True
    if not system_state.paused.is_set():
        to_set = False

    system_state.paused.clear()
    print(f"Запрос на получение зоны интереса принят")
    try:
        roi: ROI = camera.set_roi(new_roi)
    finally:
        if to_set:
            system_state.paused.set()
    
    return roi


@setup_router.post("/update-transformation-mtx", summary="Обновление матрицы трансформации")
async def update_transformation_mtx(
    camera: Zed = Depends(get_zed_instance),
    transformation_service: TransformationService = Depends(get_transformation_service),
) -> dict:
    """Обновить матрицу трансформации"""
    to_set = True
    if not system_state.paused.is_set():
        to_set = False

    system_state.paused.clear()
    print(f"Запрос на обновление матрицы трансформации принят")
    try:
        frame_data: FrameData = camera.get_frame_data()
        transformation_mtx = find_pc_transformation(frame_data.point_cloud)
        await transformation_service.update_transformation_mtx(transformation_mtx.tolist())
        return {
            "status": "success",
            "message": "Transformation matrix updated successfully",
        }
    finally:
        if to_set:
            system_state.paused.set()


@setup_router.get("/get-transformation-mtx", summary="Получение матрицы трансформации")
async def get_transformation_mtx(
    transformation_service: TransformationService = Depends(get_transformation_service),
) -> TransformationDTO:
    """Получить матрицу трансформации"""
    to_set = True
    if not system_state.paused.is_set():
        to_set = False
        
    system_state.paused.clear()
    print(f"Запрос на получение матрицы трансформации принят")
    try:
        transformation_mtx = await transformation_service.get_transformation_mtx()
        return transformation_mtx
    finally:
        if to_set:
            system_state.paused.set()


# Демонстративный эндпоинт для получения параметров камеры. На функционал не влияет.
@setup_router.get("/get-intrinsic-params")
async def get_intrinsic_params(
    camera: Zed = Depends(get_zed_instance),
) -> IntrinsicData:
    """Получить параметры камеры"""
    to_set = True
    if not system_state.paused.is_set():
        to_set = False
        
    system_state.paused.clear()
    print(f"Запрос на получение параметров камеры принят")
    try:
        intrinsic_params: IntrinsicData = camera.get_intrinsic_params()
    finally:
        if to_set:
            system_state.paused.set()
    
    return intrinsic_params
