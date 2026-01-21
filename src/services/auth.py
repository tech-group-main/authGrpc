from src.grpc_core import auth_pb2_grpc, auth_pb2
from src.grpc_core.auth_pb2 import (AuthTelegramRequest, 
                                    AuthResponse, 
                                    GetCurrentUserRequest, 
                                    GetCurrentUserResponse)

from src.utils.grpc.parce_massage import GrpcParceMassage
from src.repository.auth_repository import AuthRepository
from src.pkg.auth.auth_telegram import verify_telegram_init_data
from src.models.auth_identities import AuthProvider
from src.pkg.auth.auth import (create_access_token, 
                              verify_access_token)

import grpc
import json

class AuthService(auth_pb2_grpc.AuthServiceServicer):
    """Сервис аутентификации для обработки запросов аутентификации."""
    
    def __init__(self, repository: AuthRepository, tg_bot_token: str) -> None:
        """Инициализирует сервис аутентификации."""

        self.message = GrpcParceMassage()
        self.repository = repository
        self.TG_BOT_TOKEN = tg_bot_token

    async def GetCurrentUser(self, request, context: grpc.ServicerContext) -> auth_pb2.GetCurrentUserResponse:
        """Обрабатывает запрос получения текущего пользователя.
        
        Args:
            request: Запрос от клиента (GetCurrentUserRequest)
            context: Контекст gRPC
            
        Returns:
            GetCurrentUserResponse с информацией о пользователе
        """
        try:
            # Конвертируем gRPC сообщение в словарь
            request_dict = self.message.rpc_to_dict(request)
            request_obj = GetCurrentUserRequest(**request_dict)

            user_id = verify_access_token(request_obj.access_token)

            return GetCurrentUserResponse(
                user_id=user_id
            )
        except Exception as e:
            print(f"Error in GetCurrentUser: {e}")
            context.set_details(str(e))
            context.set_code(1)  # CANCELLED
            return GetCurrentUserResponse(
                user_id=""
            )
        
    async def AuthTelegram(self, request, context: grpc.ServicerContext) -> auth_pb2.AuthResponse:
        """Обрабатывает запрос аутентификации через Telegram.
        
        Args:
            request: Запрос от клиента (AuthTelegramRequest)
            context: Контекст gRPC
            
        Returns:
            AuthResponse с JWT токеном
        """
        try:
            # Конвертируем gRPC сообщение в словарь
            request_dict = self.message.rpc_to_dict(request)
            request_obj = AuthTelegramRequest(**request_dict)
            
            print("Request:", request_obj)
            
            # Генерируем JWT токен (в реальном приложении это должно быть сложнее)
            init_data = request_dict.get('init_data', 'unknown')

            parsed_data = verify_telegram_init_data(init_data, self.TG_BOT_TOKEN)

            print(parsed_data)

            # Парсим user JSON из строки
            user_data: dict = json.loads(parsed_data.get("user", "{}"))
            user_id = str(user_data.get("id", ""))

            user = await self.repository.get_user(
                provider=AuthProvider.TELEGRAM,
                provider_user_id=user_id
            )
            if not user:
                user = await self.repository.create_user(
                    provider=AuthProvider.TELEGRAM,
                    provider_user_id=user_id
                )
                print("User created:", user)
            else:
                print("User found:", user)


            access_token = create_access_token(subject=user.user_id)

            metadata = dict(context.invocation_metadata())

            ip_address = metadata.get("x-real-ip")
            user_agent = metadata.get("user-agent")
            client_app = metadata.get("x-client-app")

            await self.repository.revoke_active_refresh_tokens(
                user_id=user.user_id,
                user_agent=user_agent,
                client_app=client_app,
            )

            refresh_token = await self.repository.create_refresh_token(
                user_id=user.user_id,
                user_agent=user_agent,
                ip_address=ip_address,
                client_app=client_app,
                auth_provider=AuthProvider.TELEGRAM
            )

            response = AuthResponse(
                access_token=access_token,
                refresh_token=refresh_token.id  # Добавьте логику для создания refresh_token, если необходимо
            )
            return response
        except Exception as e:
            print(f"Error in AuthTelegram: {e}")
            context.set_details(str(e))
            context.set_code(1)  # CANCELLED
            return AuthResponse(
                access_token="",
                refresh_token=""
            )
        
    async def RefreshToken(self, request, context: grpc.ServicerContext) -> auth_pb2.AuthResponse:
        """Обрабатывает запрос обновления токена.
        
        Args:
            request: Запрос от клиента (RefreshTokenRequest)
            context: Контекст gRPC
            
        Returns:
            AuthResponse с новым JWT токеном
        """
        try:
            # Конвертируем gRPC сообщение в словарь
            request_dict = self.message.rpc_to_dict(request)
            request_obj = auth_pb2.RefreshTokenRequest(**request_dict)

            metadata = dict(context.invocation_metadata())

            ip_address = metadata.get("x-real-ip")
            user_agent = metadata.get("user-agent")
            client_app = metadata.get("x-client-app")

            refresh_token = await self.repository.rotate_refresh_token(
                old_refresh_id=request_obj.refresh_token,
                ip_address=ip_address,
                user_agent=user_agent,
                client_app=client_app
            )

            access_token = create_access_token(subject=refresh_token[0])

            response = AuthResponse(
                access_token=access_token,
                refresh_token=refresh_token[1]  # Возвращаем новый refresh token
            )
            return response
        except Exception as e:
            print(f"Error in RefreshToken: {e}")
            context.set_details(str(e))
            context.set_code(1)  # CANCELLED
            return AuthResponse(
                access_token="",
                refresh_token=""
            )