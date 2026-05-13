from src.api.clients.cashier_client import CashierClient
from src.components.dish_segmentation import DishSegmentation
from src.components.dish_volume_calculator import DishVolumeCalculator
from src.components.zed import Zed
from src.core.orchestrator import Orchestrator
from src.core.pipeline import Pipeline


from src.db.models.dish_model import DishModel
from src.db.models.order_model import OrderModel
from src.db.models.receipt_model import ReceiptModel
from src.db.models.transformation_model import TransformationModel
from src.db.repositories.dish_repo import DishRepo
from src.db.repositories.order_repo import OrderRepo
from src.db.repositories.receipt_repo import ReceiptRepo
from src.db.repositories.transformation_repo import TransformationRepo
from src.db.services.dish_service import DishService
from src.db.services import TransformationService
from src.db.services.order_service import OrderService
from src.db.services.receipt_service import ReceiptService
from src.dto.dish_dto import Dish
from src.dto.portion_dto import TransformationDTO
from src.dto.receipt_dto import OrderDTO, ReceiptDTO

from src.components.test_web_camera import Camera
from src.storage.minio_client import MinioClient


zed = Zed()
# zed = Camera()
dish_segmentation = DishSegmentation()
dish_volume_calculator = DishVolumeCalculator(zed.get_intrinsic_params())


transformation_repo = TransformationRepo(TransformationModel, TransformationDTO)
transformation_service = TransformationService(transformation_repo)

dish_repo = DishRepo(DishModel, Dish)
dish_service = DishService(dish_repo)

dish_repo = DishRepo(DishModel, Dish)
dish_service = DishService(dish_repo)

receipt_repo = ReceiptRepo(ReceiptModel, ReceiptDTO)
receipt_service = ReceiptService(receipt_repo)

order_repo = OrderRepo(OrderModel, OrderDTO)
order_service = OrderService(order_repo)

minio_client = MinioClient()
backend = CashierClient()

def get_transformation_service() -> TransformationService:
    return transformation_service

def get_dish_service() -> DishService:
    return dish_service


pipeline = Pipeline(
    camera=zed,
    dish_segmentation=dish_segmentation,
    dish_volume_calculator=dish_volume_calculator,
    dish_service=dish_service,
)

orchestrator = Orchestrator(
    pipeline=pipeline,
    minio_client=minio_client,
    receipt_service=receipt_service,
    order_service=order_service,
    cashier_client=backend,
)

def get_zed_instance() -> Zed:
    return zed

def get_dish_segmentation() -> DishSegmentation:
    return dish_segmentation

def get_dish_volume_calculator() -> DishVolumeCalculator:
    return dish_volume_calculator

def get_pipeline_instance() -> Pipeline:
    return pipeline

def get_orchestrator_instance() -> Orchestrator:
    return orchestrator


