import uvicorn
from src.config import settings
from src.rest_app import app


if __name__ == "__main__":
    uvicorn.run(
        app=app,
        host=settings.HOST,
        port=settings.PORT,
    )
