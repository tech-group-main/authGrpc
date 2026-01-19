from sqlalchemy.ext.asyncio import AsyncSession, AsyncEngine
from sqlalchemy import select

from src.models.auth_identities import AuthIdentitie, AuthProvider
from src.models.auth_users import AuthUsers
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