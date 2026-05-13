import numpy as np
import peewee

from src.dto.portion_dto import TransformationDTO
from ..models import TransformationModel

class TransformationRepo:

    class EntityAlreadyExists(Exception):
        def __init__(self, _model, *args) -> None:
            super().__init__(*args)
            self.model = _model

    class EntityDoesNotExist(Exception):
        def __init__(self, _model, *args):
            super().__init__(*args)
            self.model = _model
    
    class WrongFieldType(Exception):
        def __init__(self, _model, field_name, *args):
            super().__init__(*args)
            self.model = _model
            self.field_name = field_name

    def __init__(
            self, 
            transformation_model: TransformationModel, 
            transformation_mtx_dto: TransformationDTO
    ) -> None:

        self.transformation_model: TransformationModel = transformation_model
        self.transformation_mtx_dto: TransformationDTO = transformation_mtx_dto


    async def init_identity_matrix(self) -> None:
        try:
            self.transformation_model.get()
            print("Матрица трансформации найдена в базе данных")
        except peewee.DoesNotExist:
            identity = np.eye(4, dtype=np.float32)
            self.transformation_model.create(transformation_mtx=identity.tolist())
            print("Единичная матрица трансформации успешно создана")


    async def update_transformation_mtx(
            self,
            transformation_mtx: list
    ) -> None:
        try:
            mtx = self.transformation_model.get()
            if mtx:
                mtx.transformation_mtx = transformation_mtx

            mtx.save()
            print("Матрица трансформации успешно обновлена")
        except peewee.DoesNotExist:
            self.transformation_model.create(transformation_mtx=transformation_mtx)
            print("Матрица трансформации успешно создана")
        except peewee.ProgrammingError:
            raise self.WrongFieldType(self.transformation_model, "transformation_mtx")

    async def get_transformation_mtx(
        self,
    ) -> TransformationDTO:
        try:
            mtx: TransformationModel = self.transformation_model.get()
            self.transformation_mtx_dto(transformation_mtx=mtx.transformation_mtx)
            return mtx
        except peewee.DoesNotExist:
            raise self.EntityDoesNotExist(self.transformation_model)
