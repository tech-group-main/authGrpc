import asyncio
from src.server import Server

from src.config import GRPC_HOST, GRPC_PORT

print("hghjhj")

async def main():
    """Запускает gRPC сервер аутентификации."""
    server = Server(
        host=GRPC_HOST,
        port=GRPC_PORT
    )
    try:
        await server.run()
    except KeyboardInterrupt:
        await server.stop()


if __name__ == "__main__":
    print(76906986)
    asyncio.run(main())
