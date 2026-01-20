from sqlalchemy.ext.asyncio import AsyncSession, AsyncEngine
from sqlalchemy import select

from datetime import datetime, timedelta

from src.models.auth_identities import AuthIdentitie, AuthProvider
from src.models.auth_users import AuthUsers
from src.models.refresh_tokens import RefreshTokens
from src.schemes.auth_telegram_scheme import AuthIdentitieReturnScheme

class AuthRepository:
    def __init__(self, engine: AsyncEngine):
        self.engine = engine

    async def get_user(self, provider: AuthProvider, provider_user_id: str) -> AuthIdentitieReturnScheme | None:
        """Получает пользователя из базы данных по Telegram ID.
        
        Args:
            provider (AuthProvider): Провайдер аутентификации
            provider_user_id (str): ID пользователя в провайдере
            
        Returns:
            Пользовательский объект или None, если пользователь не найден
        """
        async with AsyncSession(self.engine) as session:
            query = select(AuthIdentitie).where(
                AuthIdentitie.provider == provider, 
                AuthIdentitie.provider_user_id == provider_user_id
            )
            result = await session.execute(query)
            user = result.scalars().first()
            return AuthIdentitieReturnScheme.model_validate(user) if user else None

    async def create_user(
        self, 
        provider: AuthProvider, 
        provider_user_id: str
    ) -> AuthIdentitieReturnScheme:
        """Создает нового пользователя и его идентификатор в базе данных в одной транзакции.
        
        Args:
            provider (AuthProvider): Провайдер аутентификации
            provider_user_id (str): ID пользователя в провайдере
            
        Returns:
            Созданный объект идентификации пользователя
        """
        async with AsyncSession(self.engine) as session:
            new_auth_user = AuthUsers()
            session.add(new_auth_user)
            await session.flush() 

            new_identity = AuthIdentitie(
                user_id=new_auth_user.id,
                provider=provider,
                provider_user_id=provider_user_id
            )
            session.add(new_identity)
            await session.commit()
            await session.refresh(new_identity)
            return AuthIdentitieReturnScheme.model_validate(new_identity)
    
    async def create_refresh_token(
        self,
        user_id: str,
        user_agent: str | None,
        ip_address: str | None,
        client_app: str | None,
        auth_provider: AuthProvider,
        expires_in_days: int = 30
    ) -> RefreshTokens:
        async with AsyncSession(self.engine) as session:
            refresh = RefreshTokens(
                user_id=user_id,
                user_agent=user_agent,
                ip_address=ip_address,
                client_app=client_app,
                auth_provider=auth_provider,
                expires_at=datetime.utcnow() + timedelta(days=expires_in_days)
            )
            session.add(refresh)
            await session.commit()
            await session.refresh(refresh)
            return refresh