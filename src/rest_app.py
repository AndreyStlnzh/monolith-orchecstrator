import asyncio
from fastapi import FastAPI

from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager


from src.api.routers import setup_router, core_router, component_test_router, dish_router
from src.depends import get_orchestrator_instance, get_transformation_service
# from src.app.custom_app import CustomApp

orchestrator = get_orchestrator_instance()
transformation_service = get_transformation_service()

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Для начала необходимо создать единичную матрицу
    await transformation_service.init_identity_matrix()
    asyncio.create_task(orchestrator.run())
    yield
    print("SHUTDOWN")


app = FastAPI(lifespan=lifespan)
# app = CustomApp(
#     title="Orchestrator",
# )

origins = ["*"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(
    core_router,
)

app.include_router(
    setup_router,
)

app.include_router(
    dish_router,
)

app.include_router(
    component_test_router,
)
