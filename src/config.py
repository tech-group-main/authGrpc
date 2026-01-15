import os
from dotenv import load_dotenv

load_dotenv(override=True)

GRPC_HOST_LOCAL = os.environ.get("GRPC_HOST_LOCAL", "localhost")
GRPC_PORT = os.environ.get("GRPC_PORT", "50051")

# Получение переменных окружения
DB_USER = os.environ.get("DB_USER")
DB_PASS = os.environ.get("DB_PASS")
DB_HOST = os.environ.get("DB_HOST")
DB_PORT = os.environ.get("DB_PORT")
DB_NAME = os.environ.get("DB_NAME")

IS_DEV = True

SECRET_KEY = "change_this_to_a_random_secret_in_production"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24