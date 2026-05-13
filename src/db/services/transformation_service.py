import numpy as np
from src.dto.portion_dto import TransformationDTO
from src.app.http_exceptions import EntityDoesNotExistError, WrongFieldTypeError
from ..repositories import TransformationRepo


class TransformationService:

    class TransformationMtxDoesNotExist(Exception):
        message = f"TransformationMtx does not exist in table "
        def __init__(self, _model, *args) -> None:
            super().__init__(*args)
            self.model = _model


    def __init__(self, transformation_repo) -> None:
        self.transformation_repo: TransformationRepo = transformation_repo

    async def init_identity_matrix(self):
        await self.transformation_repo.init_identity_matrix()

    async def update_transformation_mtx(
        self,
        transformation_mtx: list,
    ) -> None:
        try:
            await self.transformation_repo.update_transformation_mtx(transformation_mtx)
        except self.transformation_repo.WrongFieldType as e:
            raise WrongFieldTypeError(e.model, e.field_name)

    async def get_transformation_mtx(
        self,
    ) -> TransformationDTO:
        try:
            return await self.transformation_repo.get_transformation_mtx()
        except self.transformation_repo.EntityDoesNotExist as e:
            raise EntityDoesNotExistError(e.model)
    