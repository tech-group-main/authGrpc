from concurrent.futures import ThreadPoolExecutor
import grpc
from grpc import aio

from src.database import engine
from src.grpc_core import auth_pb2_grpc
from src.services.auth import AuthService
from src.repository.auth_repository import AuthRepository

from src.config import TG_BOT_TOKEN

class Server:
    _instance = None

    def __new__(cls, *args, **kwargs):
        """
        Создает и возвращает единственный экземпляр класса Server.

        Если экземпляр уже существует, возвращает его. В противном случае создает новый экземпляр.
        """
        if not cls._instance:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self, host: str, port: str) -> None:
        """
        Инициализирует сервер, если он еще не инициализирован.

        Устанавливает адрес сервера, создает сервер gRPC и добавляет незащищенный порт.
        """
        if not hasattr(self, 'initialized'):
            self.SERVER_ADDRESS = f'{host}:{port}'
            self.server = aio.server(ThreadPoolExecutor(max_workers=10))
            self.server.add_insecure_port(self.SERVER_ADDRESS)
            self.initialized = True

    async def register(self) -> None:
        """
        Регистрирует сервисы gRPC на сервере.

        Регистрирует сервис OrderService на gRPC сервере.
        """
        repository = AuthRepository(engine=engine)
        auth_pb2_grpc.add_AuthServiceServicer_to_server(
            AuthService(
                repository=repository,
                tg_bot_token=TG_BOT_TOKEN
            ), 
            self.server
        )

    async def run(self) -> None:
        """
        Запускает сервер и ожидает его завершения.

        Создает таблицу Order, если она еще не существует, регистрирует сервисы и запускает сервер.
        Логгирует информацию о запуске сервера.
        """
        await self.register()
        await self.server.start()
        print(f'*** Сервис gRPC запущен: {self.SERVER_ADDRESS} ***')
        await self.server.wait_for_termination()

    async def stop(self) -> None:
        """
        Останавливает сервер.

        Останавливает gRPC сервер без периода ожидания (grace period).
        Логгирует информацию о остановке сервера.
        """
        print('*** Сервис gRPC остановлен ***')
        await self.server.stop(grace=False)