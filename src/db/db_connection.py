from playhouse.sqlite_ext import PostgresqlDatabase
from src.config import settings

db = PostgresqlDatabase(
    database=settings.POSTGRESQL_DB_NAME, 
    user=settings.POSTGRESQL_USER, 
    password=settings.POSTGRESQL_PASSWORD,      
    host=settings.POSTGRESQL_HOST, 
    port=settings.POSTGRESQL_PORT
)
